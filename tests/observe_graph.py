"""Observe three fresh Linux processes per graph, excluding compilation."""

import os
import platform
import select
import signal
import sys
import tempfile
import time
from pathlib import Path


def observe(binary, case, expected):
    env = dict(os.environ, GRAPH_CASE=case)
    env.pop("GRAPH_GEOMETRY", None)
    with tempfile.TemporaryFile() as output:
        actions = [(os.POSIX_SPAWN_DUP2, output.fileno(), 1)]
        start = time.monotonic_ns()
        pid = os.posix_spawn(binary, [binary], env, file_actions=actions)
        try:
            # Wait for exit without a polling interval that could dwarf the probe.
            fd = os.pidfd_open(pid)
            try:
                ready, _, _ = select.select([fd], [], [], 30)
                if not ready:
                    raise TimeoutError(f"{case} exceeded 30 seconds")
            finally:
                os.close(fd)
        except BaseException:
            os.kill(pid, signal.SIGKILL)
            os.wait4(pid, 0)
            raise
        _, status, usage = os.wait4(pid, 0)
        elapsed = (time.monotonic_ns() - start) / 1_000_000
        if os.waitstatus_to_exitcode(status) != 0:
            raise RuntimeError(f"{case} failed with wait status {status}")
        if elapsed <= 0 or elapsed > 30_000 or usage.ru_maxrss <= 0:
            raise RuntimeError(f"{case} incomplete timing or memory evidence")
        output.seek(0)
        if output.read() != expected:
            raise RuntimeError(f"{case} output differs from the saved frame")
        return elapsed, usage.ru_maxrss


def main(binary):
    cpu = next(line.split(":", 1)[1].strip()
               for line in Path("/proc/cpuinfo").read_text().splitlines()
               if line.startswith("model name"))
    print(platform.platform(), cpu)
    print("case cols rows nodes edges groups | elapsed ms, peak KiB per process")
    for case in ("diamond", "cycle", "components", "nested", "unicode", "wrapped"):
        expected = (Path(__file__).parent / "fixtures/graph" / f"{case}.frame").read_bytes()
        header = expected.splitlines()[0].decode()
        if header.split()[0] != case:
            raise ValueError(f"wrong saved frame for {case}")
        runs = [observe(binary, case, expected) for _ in range(3)]
        print(header, *(f"| {ms:.3f}, {rss}" for ms, rss in runs))


if __name__ == "__main__":
    main(sys.argv[1])
