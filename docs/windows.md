# Windows wait and wake

Use [plain output](session.md) on Windows. Both
`eddatui.open_session` and `eddatui.open_session_fds` return `.Plain`
before opening the console, even with a nonempty `TERM`. The shared
[guard](../pkg/eddatui/session.blood),
`eddatui.supports_session_wait(std.os.target())`, allows Linux and macOS
to try entry. Callers must still handle plain and failed sessions.

## Windows application results

[PR #22](https://github.com/eddacraft/eddacraft-tui-blood/pull/22)
ran three applications per Windows host in
[run 51832070135](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51832070135)
on 2026-12-25 UTC. Blood 0.0.19 on Linux emitted LLVM IR. Clang on
each Windows host built the executables. The
[observer](../tests/linked_app.py) verified the PE architecture of each
binary and ran it with redirected streams and `TERM=xterm-256color`.

| Host | CPU | Native Clang | Applications passed | Live console and recovery |
| --- | --- | --- | --- | --- |
| Windows Server 2025 | x86-64 | 20.1.8 | 3 of 3 | Untested |
| Windows 11 | ARM64 | 22.1.8 | 3 of 3 | Untested |

All six processes exited zero within ten seconds each. On both targets
the label printed `eddacraft` followed by one newline. The session probe
wrote only `plain` to stdout. The wait probe selected the real OS and
wrote only `unavailable` followed by a newline to stderr. Neither probe
emitted terminal controls. The wait probe returned at the guard before
opening a host or waiting for input.

Blood 0.0.19 had no native compiler archive for either Windows target.
These [platform checks](platforms.md) leave the full Blood suite,
interactive input and mode restoration untested on Windows.

## Why the guard stays closed

The [lockfile](../package.lock) selects Blood 0.0.28, which includes the
upstream Windows wake channel. The guard still returns plain output on
Windows because no native console run has qualified that path here. Use the
[native probe](#repeat-the-native-console-probe) before changing it.

The original guard came from Blood 0.0.19.

On 2026-12-23 upstream closed [issue 283](https://github.com/anomalyco/blood/issues/283)
via [PR 392](https://github.com/anomalyco/blood/pull/392), merged into
`dev` at `6c85874`. The PR reports a Windows 11 x64 run of that fix.
Blood 0.0.19 at `2d107f137191b2c89b36998034017627a48fbf34` predates it.

1. `blood show std.os.target_os` identifies Windows as tag 2. The 0.0.19
   [wake code](https://github.com/anomalyco/blood/blob/2d107f137191b2c89b36998034017627a48fbf34/pkg/terminal/wake.blood#L70-L148)
   checks the OS alone. For both CPUs, open returns an inert channel
   with status `-ENOSYS`, signalling does nothing and both wait methods
   return `-ENOSYS`. The separate
   [console entry](https://github.com/anomalyco/blood/blob/2d107f137191b2c89b36998034017627a48fbf34/pkg/terminal/host.blood#L377-L397)
   can already change console modes.
2. [Runtime.poll_host](https://github.com/anomalyco/blood/blob/2d107f137191b2c89b36998034017627a48fbf34/pkg/tui/engine/host.blood#L581-L594)
   calls `wait_host`, retries `-EINTR` and propagates `-ENOSYS`.
   At the first such wait [tui.run](https://github.com/anomalyco/blood/blob/2d107f137191b2c89b36998034017627a48fbf34/pkg/tui/engine/settle.blood#L775-L886)
   sets status 1 and breaks. A host close error takes precedence.
   Our [event pump](../pkg/eddatui/wake.blood) uses the same wake channel.

## Repeat the fallback check on Linux

With the [checkout tools](../README.md) and Python 3.11+, run

```sh
blood pkg fetch
blood check
BLOOD_NO_VERDICT_CACHE=1 blood test -k windows_fallback
python3 tests/windows_probe.py
```

On 2026-12-23 all six [Linux probe cases](../tests/windows_probe.py)
passed on private PTYs. Both simulated Windows CPUs reported
`unavailable`. That run included no native Windows build or console.

The synthetic `windows-x86-64` and `windows-arm64` inputs both select
the Windows OS fact. Each must give only `unavailable` on stderr, no `opening host`
marker and zero terminal bytes. The Linux x86-64 control exercises the
first wait, a literal x, a worker wake without input and an 80×24 to
96×32 resize. A second run sends focus and size reports before and
alongside the key, then an in-band resize and a size-change signal.
Other cases check a wrong key and SIGINT during the first prompt. All
six cases compare final terminal modes and descriptor flags.

## Repeat the native console probe

The following procedure requires a native Blood toolchain for the pin.
Use a fresh disposable console on each architecture, with both standard
streams attached. Record the OS build, console application and version,
CPU, process architecture, compiler versions, checkout and locked revision.
Run from the checkout root with the pinned native toolchain. In PowerShell
use a new output path so an old build cannot be mistaken for this probe.

```powershell
git rev-parse HEAD
blood --version
clang --version
[Environment]::OSVersion.Version
[Runtime.InteropServices.RuntimeInformation]::ProcessArchitecture
$probe = Join-Path $env:TEMP ("windows-probe-" + [guid]::NewGuid() + ".exe")
blood pkg fetch
if ($LASTEXITCODE) { throw "Fetch failed" }
blood check
if ($LASTEXITCODE) { throw "Check failed" }
blood --frozen build windows_probe.main -o $probe
if ($LASTEXITCODE) { throw "Build failed" }
$env:EDDATUI_WINDOWS_PROBE = "console"
& $probe
$LASTEXITCODE
```

Compare `GetConsoleMode` for standard input and output before and after
the run. Record the exact prompts, diagnostics, exit code, final cursor,
screen and echo. Set an external 45-second limit on this single run.
Missing tools, a cross-build, absent mode evidence or a skipped run leave
qualification open. Preserve build failures and timeouts in the record.

With the current guard expect **unavailable** and exit 0, with no prompt or mode
change. Stop there. Only `console` selects the real OS. An unset probe
mode does nothing.

For a future guard update, use a supported non-dumb
`TERM` and exercise the [same probe](../examples/windows_probe/main.blood).

1. Expect `opening host`, then `First wait. Press x.` Press lowercase x
   once within 15 seconds, without Enter. The probe decodes unsolicited
   focus and size reports without extending this deadline.
2. Keep the console still. A separate worker sleeps 300 ms and publishes
   a timestamp. Within three seconds the owner must receive the wake alone
   and a timestamp later than its pre-wait sample.
3. At `Worker woke the host. Resize now.`, resize once within 15 seconds.
   Expect the changed dimensions and `closed` after teardown, exit 0 and
   restored modes. The probe accepts a size-change signal, a decoded size
   report or both, and checks the host dimensions. A failed stage exits 1.

Record results separately for each architecture. Only a successful native
interactive trace with observed restoration can qualify that target.

## Linux emulator control

In an earlier Linux control we ran `EDDATUI_WINDOWS_PROBE=console .blood/windows_probe` on
Linux x86-64 in WezTerm 20261213-151505-e404ea20 on an isolated Xvfb
display. With the probe starting at 80×24, press x and wait for the
worker prompt. Resizing to 96×32 produced `resize 96x32, closed` and
exit 0. A separate SIGINT at the first prompt ended by signal 2. Both
restored termios and input file status flags. This exercises real focus
reports on Linux. That emulator run exercised neither Windows architecture.
