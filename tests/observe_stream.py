"""Time matched headless frames and observe one Linux process running both modes."""

import math
import os
import platform
import select
import signal
import sys
import tempfile
import time
from pathlib import Path
from statistics import median

TRACES = 30
# class, columns, rows, cached measurements, cached passes, fresh measurements
TRACE = (
    ("cold", 60, 9, 45, 1, 45),
    ("warm", 60, 9, 0, 0, 45),
    ("append", 60, 9, 37, 1, 82),
    ("move", 60, 9, 0, 1, 82),
    ("shrink", 36, 8, 0, 1, 82),
    ("expand", 60, 9, 0, 1, 82),
)


def observe(binary):
    with tempfile.TemporaryFile() as output:
        actions = [(os.POSIX_SPAWN_DUP2, output.fileno(), 1)]
        start = time.monotonic_ns()
        env = dict(os.environ, STREAM_BENCH="1")
        pid = os.posix_spawn(binary, [binary], env, file_actions=actions)
        try:
            fd = os.pidfd_open(pid)
            try:
                if not select.select([fd], [], [], 30)[0]:
                    raise TimeoutError("replay exceeded 30 seconds")
            finally:
                os.close(fd)
        except BaseException:
            os.kill(pid, signal.SIGKILL)
            os.wait4(pid, 0)
            raise
        _, status, usage = os.wait4(pid, 0)
        elapsed = time.monotonic_ns() - start
        if os.waitstatus_to_exitcode(status) != 0:
            raise ValueError(f"replay failed with wait status {status}")
        if not 0 < elapsed <= 30_000_000_000 or usage.ru_maxrss <= 0:
            raise ValueError("missing or out-of-bounds process observation")
        output.seek(0)
        return output.read().decode().splitlines(), elapsed, usage.ru_maxrss


def summarize(lines, elapsed):
    if len(lines) != TRACES * len(TRACE):
        raise ValueError(f"expected {TRACES * len(TRACE)} matched frames, got {len(lines)}")
    times = [[] for _ in TRACE]
    for index, line in enumerate(lines):
        run, step = divmod(index, len(TRACE))
        name, cols, rows, queries, passes, fresh = TRACE[step]
        fields = line.split()
        if fields[:2] != ["equal", name]:
            raise ValueError(f"trace {run}, {name} missing or unequal")
        counts = list(map(int, fields[2:-2]))
        if counts != [run, cols, rows, queries, passes, fresh, 1]:
            raise ValueError(f"trace {run}, {name} unexpected size or work counts {counts}")
        cached_ns, fresh_ns = map(int, fields[-2:])
        if min(cached_ns, fresh_ns) <= 0:
            raise ValueError(f"trace {run}, {name} missing timing")
        times[step].append((cached_ns, fresh_ns))
    if sum(sum(pair) for group in times for pair in group) > elapsed:
        raise ValueError("frame durations exceed process time")
    print("frame grid mode n width_queries layouts median_us p95_us")
    for (name, cols, rows, queries, passes, fresh), pairs in zip(TRACE, times):
        modes = (("cached", queries, passes), ("fresh", fresh, 1))
        for (mode, width_queries, layouts), samples in zip(modes, zip(*pairs)):
            p95 = sorted(samples)[math.ceil(0.95 * len(samples)) - 1]
            print(name, f"{cols}x{rows}", mode, len(samples), width_queries, layouts,
                  f"{median(samples)/1000:.3f}", f"{p95/1000:.3f}")


def main(binary):
    cpu = next(line.split(":", 1)[1].strip()
               for line in Path("/proc/cpuinfo").read_text().splitlines()
               if line.startswith("model name"))
    print(platform.platform(), cpu, "Python", platform.python_version())
    lines, elapsed, rss = observe(binary)
    summarize(lines, elapsed)
    print(f"Combined process including startup: {elapsed/1e6:.3f} ms, peak {rss} KiB")


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except (OSError, ValueError) as exc:
        sys.exit(f"Incomplete stream observation: {exc}")
