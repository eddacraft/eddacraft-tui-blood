# Linux console recovery

The live check used Ubuntu 25.10 x86-64, Blood 0.0.19, Clang 20.1.8 and
WezTerm 20261213-151505-e404ea20. We ran a native Linux process in a real
emulator on a private Xvfb display with software rendering. This covers
that emulator configuration only. No physical console was exercised.
See the [target matrix](qualification.md) and [Windows limits](windows.md).

## Repeat the check

Follow the [tool setup](../README.md#run-the-example) and run

```sh
blood check
blood --frozen build windows_probe.main -o .blood/windows_probe
python3 tests/windows_probe.py
```

The Python suite uses private pseudo-terminals. Two inputs simulate the
Windows target guard. For live input, run the [same native
executable](../examples/windows_probe/main.blood) with `console` so it
selects the running OS. The historical name of the executable describes
the wait regression it checks.

In a fresh, disposable 80×24 WezTerm window, use the same [display
settings](../tests/observe_images.py) as the image observer. Start the
following Python program from the repository root with stdin and stdout
on that terminal. Run it twice, once with `interrupt = False` and once
with `interrupt = True`. The pause before and after each run allows a
screen capture. The cursor should be a steady block at row 5, column 7
(counting from one). Keep the window focused.

```python
import fcntl, os, signal, subprocess, termios, time

interrupt = False

def state():
    return termios.tcgetattr(0), fcntl.fcntl(0, fcntl.F_GETFL)

os.write(1, b"\033[2J\033[HRECOVERY\033[5;7H\033[2 q")
time.sleep(2)
before = state()
assert os.get_terminal_size(0) == (80, 24)
with subprocess.Popen(
    [".blood/windows_probe"], stderr=subprocess.PIPE,
    env=dict(os.environ, EDDATUI_WINDOWS_PROBE="console"),
) as probe:
    try:
        if interrupt:
            time.sleep(1)
            probe.send_signal(signal.SIGINT)
        _, log = probe.communicate(timeout=35)
    finally:
        if probe.poll() is None:
            probe.kill()
restored = state() == before
time.sleep(2)
assert restored
assert probe.returncode == (-signal.SIGINT if interrupt else 0)
assert log == b"opening host\n" + (b"" if interrupt else b"resize 96x32, closed\n")
```

1. At `First wait. Press x.`, press lowercase x once within 15 seconds.
   Do not press Enter. In the interruption run **leave the prompt alone**
   and let the driver send SIGINT during that first wait.
2. After `Key received. Do not type or resize.`, leave the terminal quiet.
   A different thread sleeps 300 ms and publishes its timestamp. The owner
   must get just a wake event within three seconds, with a timestamp
   later than its pre-wait sample.
3. At `Worker woke the host. Resize now.`, resize once to 96×32 within
   15 seconds. Compare the restored screen during the final pause.

## Observations

| Case | Final size | Diagnostic lines | Process result | Modes and cursor |
| --- | --- | --- | --- | --- |
| Key, quiet wake, resize | 96×32 | `opening host`, `resize 96x32, closed` | 0 | Restored |
| SIGINT at first wait | 80×24 | `opening host` | Signal 2 | Restored |

The live observer used a separate process to send the key and change
the window size. It bounded each probe wait to 35 seconds. Both runs
restored every termios field and the input descriptor flags. In each
case the upper-left 800×528 pixels matched the original capture exactly,
including the recovery text and cursor. The enlarged area had no ink.

The first development run failed when WezTerm sent a focus report before
the key. The probe now decodes unsolicited focus and size reports under
the original deadline. The private PTY suite replays that input, wrong
keys and interruption. Other console applications and OS combinations
still need their own observations.
