"""Build outside the Blood test lock. Use only private pipes and a PTY."""

import fcntl
import os
from pathlib import Path
import select
import subprocess
import termios
import time

from probe_build import built_probe


def line(pipe):
    deadline = time.monotonic() + 5
    buf = bytearray()
    while len(buf) < 128:
        left = deadline - time.monotonic()
        if left <= 0 or not select.select([pipe], [], [], left)[0]:
            raise TimeoutError(f"incomplete marker {buf!r}")
        byte = pipe.read(1)
        if not byte:
            raise EOFError(f"incomplete marker {buf!r}")
        buf.extend(byte)
        if byte == b"\n":
            return buf.decode()
    raise AssertionError("oversize probe marker")


def blocked(child):
    tid = int(line(child.stderr))
    if tid == child.pid:
        raise AssertionError("task ran on its owner")
    thread = Path(f"/proc/{child.pid}/task/{tid}")
    deadline = time.monotonic() + 5
    # Reject transient waits and do not mistake another idle pool thread for
    # the producer. No other blocking call follows the ID before send/recv.
    samples = 0
    while time.monotonic() < deadline:
        wait = (thread / "wchan").read_text()
        samples = samples + 1 if "futex" in wait else 0
        if samples == 2:
            return
        time.sleep(0.002)
    raise TimeoutError(f"worker {tid} never slept in a futex, last wait {wait!r}")


def host(binary):
    master, slave = os.openpty()
    try:
        initial = termios.tcgetattr(slave), fcntl.fcntl(slave, fcntl.F_GETFL)
        with subprocess.Popen(
            [binary], env={"EDDATUI_EVENT_PROBE": "pty", "TERM": "xterm-256color"},
            bufsize=0, stdin=slave, stdout=slave, stderr=subprocess.PIPE,
        ) as child:
            try:
                if line(child.stderr) != "ready\n":
                    raise AssertionError("missing host wake")
                os.write(master, b"x")
                _, stderr = child.communicate(timeout=5)
                if child.returncode or stderr != b"EVENT-WAKE@1 host\n":
                    raise AssertionError((child.returncode, stderr))
                if initial != (termios.tcgetattr(slave), fcntl.fcntl(slave, fcntl.F_GETFL)):
                    raise AssertionError("host left different terminal modes or file status flags")
                print(stderr.decode(), end="")
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=5)
    finally:
        os.close(master)
        os.close(slave)


def run(binary):
    host(binary)
    with subprocess.Popen(
        [binary], env={"EDDATUI_EVENT_PROBE": "1"}, bufsize=0,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ) as child:
        try:
            for mode in ("empty", "full"):
                blocked(child)
                child.stdin.write(b"x")
                marker = line(child.stdout)
                if marker != f"EVENT-CLOSE@1 {mode}\n":
                    raise AssertionError(marker)
                print(marker, end="")
            stdout, stderr = child.communicate(timeout=5)
            if child.returncode or stderr:
                raise AssertionError((child.returncode, stderr))
            print(stdout.decode(), end="")
        finally:
            if child.poll() is None:
                child.kill()
                child.wait(timeout=5)


if __name__ == "__main__":
    with built_probe("event_probe") as binary:
        run(binary)
