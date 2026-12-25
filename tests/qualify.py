"""QUAL-TRACE@1. Compare matched ANSI traces from the frozen Linux workload."""

import math
import os
import platform
import statistics
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

BINARY = Path(__file__).resolve().parents[1] / ".blood" / "qualify"
FRAMES = 40


@dataclass
class Observation:
    durations_ns: list[int]
    sizes: list[int]
    output: bytes
    idle_ns: int
    cpu_ns: int
    peak_kib: int
    elapsed_ns: int


def observe(trace):
    start = time.monotonic_ns()
    run = subprocess.run(
        [BINARY], env=dict(os.environ, EDDATUI_QUALIFY=trace, EDDATUI_COMPARE=""),
        stdin=subprocess.DEVNULL, capture_output=True, check=True, timeout=10,
    )
    elapsed = time.monotonic_ns() - start
    lines = run.stderr.decode().splitlines()
    if not lines or not lines[-1].startswith("idle "):
        raise ValueError(f"{trace}: missing idle and memory observation")
    fields = lines.pop().split()
    if len(fields) != 6 or fields[3] != "VmHWM:" or fields[5] != "kB":
        raise ValueError(f"{trace}: missing executable's RSS high-water mark")
    _, wall_ns, cpu_ns, _, rss_kib, _ = fields
    wall, cpu, rss = int(wall_ns), int(cpu_ns), int(rss_kib)
    if wall < 1_000_000_000 or cpu < 0 or rss <= 0:
        raise ValueError(f"{trace}: invalid idle or memory observation")
    times, sizes = parse_samples(trace, lines, run.stdout, elapsed - wall)
    return Observation(times, sizes, run.stdout, wall, cpu, rss, elapsed)


def parse_samples(trace, lines, output, elapsed_ns):
    """Check both Linux observers against their actual pipe output and wall time."""
    if len(lines) != FRAMES:
        raise ValueError(f"{trace}: expected {FRAMES} samples, got {len(lines)}")
    times, sizes = [], []
    for i, line in enumerate(lines):
        name, index, ns, size = line.split()
        if name != trace or int(index) != i or min(int(ns), int(size)) <= 0:
            raise ValueError(f"{trace}: invalid sample {i}: {line}")
        times.append(int(ns))
        sizes.append(int(size))
    if sum(sizes) != len(output) or sum(times) > elapsed_ns:
        raise ValueError(f"{trace}: inconsistent output or timing")
    return times, sizes


def main():
    print(platform.platform(), "Python", platform.python_version())
    print("trace frames median_us p95_us bytes idle_ms idle_cpu_ms peak_KiB process_ms")
    for trace in ("streaming", "scrolling", "overlay"):
        sample = observe(trace)
        repeat = observe(trace)
        if sample.sizes != repeat.sizes or sample.output != repeat.output:
            raise ValueError(f"{trace}: replay differs")
        times = sample.durations_ns
        p95 = sorted(times)[math.ceil(0.95 * len(times)) - 1]
        print(trace, len(times), f"{statistics.median(times)/1000:.3f}",
              f"{p95/1000:.3f}", len(sample.output), f"{sample.idle_ns/1e6:.3f}",
              f"{sample.cpu_ns/1e6:.3f}", sample.peak_kib, f"{sample.elapsed_ns/1e6:.3f}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        sys.exit(f"Incomplete QUAL-TRACE@1 observation: {exc}")
