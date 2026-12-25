"""PAR-TRACE@1 and PAR-COST@1. Compare 40 fixed ticks through the stdout write."""

import math
import os
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import tempfile
import time

from qualify import FRAMES, parse_samples
from reference import REVISION, build_reference

ROOT = Path(__file__).resolve().parents[1]
ROWS = 12
COLS = 80


def check_frame(trace, i, lines):
    rows = []
    for y, line in enumerate(lines):
        prefix = f"{i} {y} "
        if not line.startswith(prefix) or len(line) > len(prefix) + COLS:
            raise ValueError(f"{trace}: malformed row {y} at frame {i}")
        rows.append(line[len(prefix):].rstrip(" "))
    if trace == "streaming":
        expected = [" ".join(f"sample {n}" for n in range(start, min(start + 5, i + 1)))
                    for start in range(0, ROWS * 5, 5)]
        valid = rows == expected
    elif trace == "scrolling":
        valid = rows[0] == "Logs (52)" and all(
            rows[y].endswith(f"record {i + 1 + y}") for y in range(1, ROWS))
    else:
        opened = i % 2 == 0
        valid = ("Profile" in rows[0] and "Name Kim" in rows[1]
                 and (rows[2][20:27] == "┌Review") == opened
                 and ("Save profile?" in rows[3]) == opened)
    if not valid:
        raise ValueError(f"{trace}: wrong content at frame {i}: {rows}")
    return rows


def check_output(trace, lines, output, elapsed):
    times, sizes = parse_samples(trace, lines, output, elapsed)
    packets = []
    offset = 0
    for i, size in enumerate(sizes):
        packet = output[offset:offset + size]
        if packets and packets[-1] == packet:
            raise ValueError(f"{trace}: unchanged ANSI packet at frame {i}")
        packets.append(packet)
        offset += size
    return times, packets


def check_rejections():
    """Guard against reporting partial or stationary traces as successful runs."""
    samples = [f"streaming {i} 10 1" for i in range(FRAMES)]
    output = bytes(range(FRAMES))
    check_output("streaming", samples, output, FRAMES * 10)
    for broken, data in (
        (samples[:-1], output[:-1]),
        (["streaming 0 0 1", *samples[1:]], output),
        (samples, output[:-1]),
        (samples, b"x" * FRAMES),
    ):
        try:
            check_output("streaming", broken, data, FRAMES * 10)
        except ValueError:
            continue
        raise ValueError("accepted a malformed trace")


def observe(binary, trace, replay):
    env = dict(os.environ, EDDATUI_QUALIFY=trace, EDDATUI_COMPARE="replay" if replay else "measure")
    env.pop("NO_COLOR", None)
    start = time.monotonic_ns()
    run = subprocess.run([binary], env=env, stdin=subprocess.DEVNULL,
                         capture_output=True, check=True, timeout=10)
    elapsed = time.monotonic_ns() - start
    lines = run.stderr.decode().splitlines()
    if len(lines) != FRAMES + 1 + (FRAMES * ROWS if replay else 0):
        raise ValueError(f"{trace}: incomplete or unexpected instrumentation ({len(lines)} lines)")
    frames = []
    if replay:
        frames = [check_frame(trace, i, lines[i * ROWS:(i + 1) * ROWS]) for i in range(FRAMES)]
        lines = lines[FRAMES * ROWS:]
    fields = lines.pop().split()
    if (len(fields) != 6 or fields[:2] != ["frames", f"{COLS}x{ROWS}"]
            or fields[3] != "VmHWM:" or fields[5] != "kB"):
        raise ValueError(f"{trace}: missing geometry, process CPU or RSS")
    cpu, peak = int(fields[2]), int(fields[4])
    if min(cpu, peak) <= 0:
        raise ValueError(f"{trace}: invalid process CPU or RSS")
    times, packets = check_output(trace, lines, run.stdout, elapsed)
    return times, packets, cpu, peak, frames


def compare(binaries, trace):
    report = []
    captures = []
    for name, binary in binaries.items():
        times, packets, cpu, peak, _ = observe(binary, trace, False)
        _, again, _, _, frames = observe(binary, trace, True)
        if packets != again:
            raise ValueError(f"{name} {trace}: replay differs")
        captures.append((packets, frames))
        median = statistics.median(times)
        p95 = sorted(times)[math.ceil(0.95 * len(times)) - 1]
        report.append(f"{name} {trace} {len(times)} {median/1000:.3f} {p95/1000:.3f} "
                      f"{cpu/1e6:.3f} {peak} {sum(map(len, packets))}")
    (a, first), (b, second) = captures
    changed = sum(x != y for x, y in zip(first, second, strict=True))
    ansi = sum(x != y for x, y in zip(a, b, strict=True))
    report.append(f"{trace} differing frames, text {changed}/{FRAMES}, ANSI {ansi}/{FRAMES}")
    return report


def main():
    if (platform.system(), platform.machine()) != ("Linux", "x86_64"):
        raise ValueError("requires Linux x86-64")
    check_rejections()
    print(platform.platform(), "Python", platform.python_version())
    print(next(line for line in Path("/proc/cpuinfo").read_text().splitlines()
               if line.startswith("model name")))
    for tool in ("blood", os.environ.get("BLOOD_CC", "clang"), "rustc", "cargo"):
        print(subprocess.check_output([tool, "--version"], text=True, timeout=10).splitlines()[0])
    print("Release builds, eddacraft-tui", REVISION)
    print("80x12, 16 ms virtual ticks, startup excluded, first paint included")
    print("Frame = update through ANSI diff and pipe write, CPU = frame loop, RSS = image peak")
    with tempfile.TemporaryDirectory() as tmp:
        blood = Path(tmp) / "qualify"
        subprocess.run(["blood", "--frozen", "build", "qualify.main", "--release", "-o", blood],
                       check=True, cwd=ROOT, timeout=300)
        rust = build_reference(Path(tmp), "compare", Path(__file__).with_suffix(".rs").read_text())
        report = ["impl trace frames median_us p95_us process_cpu_ms peak_KiB ANSI_bytes"]
        for trace in ("streaming", "scrolling", "overlay"):
            report.extend(compare({"Blood": blood, "Rust": rust}, trace))
        print("\n".join(report))


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, subprocess.SubprocessError, ValueError) as exc:
        sys.exit(f"Incomplete PAR-002 observation: {exc}")
