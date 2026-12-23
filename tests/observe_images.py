"""Optional Linux display test. Requires WezTerm, Xvfb, xauth, xdotool and Pillow."""

import fcntl
import os
from pathlib import Path
import select
import subprocess
import sys
import tempfile
import termios
import time
import tty

from PIL import ImageGrab


SCRIPT = Path(__file__).resolve()
HOME = Path.home()
CASES = ("reference", "direct", "query-failure", "placement-failure")
CONFIG = """return {
    enable_wayland = false, front_end = "Software", enable_tab_bar = false,
    check_for_updates = false, exit_behavior = "Close", font_size = 12,
    initial_cols = 80, initial_rows = 24,
    window_padding = {left=0, right=0, top=0, bottom=0}
}"""


def run(program):
    print(subprocess.check_output(["wezterm", "--version"], text=True).strip())
    with tempfile.TemporaryDirectory(prefix="eddatui-images-") as directory:
        env = {key: os.environ[key] for key in ("PATH", "LD_LIBRARY_PATH", "USER")
               if key in os.environ}
        env.update(HOME=directory, TMPDIR=directory, XDG_RUNTIME_DIR=directory,
                   LANG="C.UTF-8", LIBGL_ALWAYS_SOFTWARE="1")
        subprocess.run(
            ["xvfb-run", "-a", "-s", "-nolisten tcp -screen 0 1280x900x24",
             sys.executable, SCRIPT, "--observe", program.resolve(strict=True)],
            env=env, check=True, timeout=90,
        )


def stages(case):
    yield "initial"
    if case in ("direct", "placement-failure"):
        yield "place"
    if case == "direct":
        yield from ("cover", "repaint", "resize", "move", "remove")
    else:
        if case != "reference":
            yield "partial"
        yield "fallback"
    yield "exit"


def wait(path):
    deadline = time.monotonic() + 8
    while not path.exists():
        if time.monotonic() >= deadline:
            raise TimeoutError(path)
        time.sleep(0.04)


def send(data):
    while data:
        written = os.write(1, data)
        if not written:
            raise OSError("terminal write failed")
        data = data[written:]


def forward(proc):
    frame = proc.stdout.readline(262144)
    assert frame.endswith(b"\n") and b"\r" not in frame
    send(frame[:-1])
    return frame[:-1]


def bridge(program, case, folder):
    """Inside WezTerm. Forward the fixture bytes, with no line discipline."""
    wait(folder / "go")
    settings = termios.tcgetattr(0)
    flags = fcntl.fcntl(0, fcntl.F_GETFL)
    assert os.get_terminal_size(0) == (80, 24)
    with subprocess.Popen(
        [program], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL, env=dict(os.environ, EDDATUI_IMAGE_PROBE=case),
    ) as proc:
        try:
            tty.setraw(0)
            send(b"\033[?1049h\033[?25l\033[2J")
            for step in stages(case):
                if step == "place":
                    query = forward(proc)
                    assert b"i=31" in query and b"a=q" in query
                    reply = b""
                    deadline = time.monotonic() + 2
                    while not reply.endswith(b"\033\\"):
                        remaining = deadline - time.monotonic()
                        assert remaining > 0 and select.select([0], [], [], remaining)[0]
                        packet = os.read(0, 2048)
                        assert packet and len(reply) + len(packet) <= 2048
                        reply += packet
                    assert reply == b"\033_Gi=31;OK\033\\"
                    proc.stdin.write(reply)
                    proc.stdin.close()
                if step == "exit":
                    assert proc.stdout.read(1) == b"" and proc.wait(4) == 0
                    send(b"\033[?1049l\033[?25h")
                    termios.tcsetattr(0, termios.TCSANOW, settings)
                    assert termios.tcgetattr(0) == settings
                    assert fcntl.fcntl(0, fcntl.F_GETFL) == flags
                elif step not in ("initial", "resize"):
                    wire = forward(proc)
                    if step == "partial":
                        assert b"\033_G" in wire and not wire.endswith(b"\033\\")
                (folder / step).touch()
                wait(folder / (step + "-seen"))
        finally:
            termios.tcsetattr(0, termios.TCSANOW, settings)
            if proc.poll() is None:
                proc.kill()


def xdo(*args):
    result = subprocess.run(["xdotool", *args], capture_output=True,
                            text=True, timeout=4)
    if result.returncode and not (args[0] == "search" and result.returncode == 1):
        result.check_returncode()
    return result.stdout


def find_window(proc):
    for _ in range(100):
        ids = xdo("search", "--onlyvisible", "--class", "EddaProbe").splitlines()
        if ids:
            return ids[0]
        if proc.poll() is not None:
            break
        time.sleep(0.08)
    raise RuntimeError("private emulator did not open")


def check_window(window, case, step):
    if step == "resize":
        xdo("windowsize", window, "960", "704")
    time.sleep(1 if step == "resize" else 0.45)
    geometry = dict(line.split("=", 1) for line in
                    xdo("getwindowgeometry", "--shell", window).splitlines())
    x, y, w, h = (int(geometry[k]) for k in ("X", "Y", "WIDTH", "HEIGHT"))
    resized = case == "direct" and step in ("resize", "move", "remove", "exit")
    assert (w, h) == ((960, 704) if resized else (800, 528)), (w, h)
    image = ImageGrab.grab(xdisplay=os.environ["DISPLAY"], bbox=(x, y, x+w, y+h))
    pixels = image.load()
    coloured = [(i, j) for j in range(h) for i in range(w)
                if abs(pixels[i, j][0] - pixels[i, j][1]) > 150]
    print(case, step, len(coloured), flush=True)
    if step in ("place", "repaint", "resize", "move"):
        x0, y0 = (80, 110) if step == "move" else (40, 44)
        assert len(coloured) == 1760
        assert all(x0 <= i < x0 + 40 and y0 <= j < y0 + 44 for i, j in coloured)
        for i in range(4):
            for j in range(4):
                colour = (255, 0, 0) if (i+j) % 2 == 0 else (0, 255, 0)
                assert pixels[x0 + i*10 + 5, y0 + j*11 + 5][:3] == colour
    elif step != "partial":
        assert not coloured
        if step in ("cover", "fallback"):
            assert image.getbbox()
    if step == "fallback":
        return image.tobytes()


def observe(program):
    config = HOME / "wezterm.lua"
    config.write_text(CONFIG)
    for case in CASES:
        folder = HOME / case
        folder.mkdir()
        with subprocess.Popen(
            ["wezterm", "--config-file", config, "start", "--always-new-process",
             "--class", "EddaProbe", "--", sys.executable, SCRIPT,
             "--bridge", program, case],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
        ) as proc:
            try:
                window = find_window(proc)
                xdo("windowfocus", window)
                time.sleep(1.5)
                (folder / "go").touch()
                for step in stages(case):
                    wait(folder / step)
                    screen = check_window(window, case, step)
                    if step == "fallback":
                        if case == "reference":
                            reference = screen
                        else:
                            assert screen == reference
                    (folder / (step + "-seen")).touch()
                assert proc.wait(5) == 0
            finally:
                if proc.poll() is None:
                    proc.kill()


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run with assertions enabled")
    if len(sys.argv) == 2:
        run(Path(sys.argv[1]))
    elif (HOME.name.startswith("eddatui-images-")
          and os.environ.get("DISPLAY", "").startswith(":")
          and Path(os.environ.get("XAUTHORITY", "/")).is_relative_to(HOME)):
        if len(sys.argv) == 3 and sys.argv[1] == "--observe":
            observe(sys.argv[2])
        elif len(sys.argv) == 4 and sys.argv[1] == "--bridge" and sys.argv[3] in CASES:
            bridge(sys.argv[2], sys.argv[3], HOME / sys.argv[3])
        else:
            sys.exit("Unknown private invocation")
    else:
        sys.exit("Usage: python3 tests/observe_images.py .blood/image_probe")
