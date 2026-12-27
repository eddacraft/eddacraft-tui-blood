# Native qualification and runtime measurements

The checkout now pins Blood 0.0.25. The dated results below used Blood
0.0.19 and have not been repeated on every host.

## Hosted checks on six targets

[PR #22](https://github.com/eddacraft/eddacraft-tui-blood/pull/22)
passed [run 51832070135](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51832070135)
on 2026-12-25 UTC. The jobs checked out GitHub's test merge `6f5957a`
for head `6959292`. All six hosts ran the label example with redirected
streams. It exited zero within ten seconds, printed `eddacraft` and one
newline on stdout and left stderr empty.

| Host | CPU | Compiler on host | Checks passed | Session and recovery |
| --- | --- | --- | --- | --- |
| Ubuntu 24.04 | x86-64 | Blood 0.0.19, Clang 18.1.3 | 235 Blood tests, 2 consumer tests, APS lint and Rust comparison runs | Private PTYs including interruption |
| Ubuntu 24.04 | ARM64 | Blood 0.0.19, Clang 18.1.3 | 235 Blood tests and 2 consumer tests | Private PTYs including interruption |
| macOS 15.8.3 | ARM64 | Blood 0.0.19, Apple Clang 17 | 25 selected Blood tests and 2 consumer tests | 4 private PTY cases restored on normal exit, interruption untested |
| macOS 15.8.3 | x86-64 | Apple Clang 17 | 1 application (label) | Untested |
| Windows Server 2025 | x86-64 | Clang 20.1.8 | 3 applications (label, session, wait) | Plain output, wait unavailable, recovery untested |
| Windows 11 | ARM64 | Clang 22.1.8 | 3 applications (label, session, wait) | Plain output, wait unavailable, recovery untested |

Both Linux hosts ran the full suite. The macOS ARM64 selection covered
`package_smoke` (1), `frame_harness` (6), `shell_theme` (11),
`widget_wrapper` (3) and `graph_scale` (4). All three hosts reported
0 skipped and 0 refused among the selected tests. Intel macOS and both Windows
hosts lack a native compiler archive for Blood 0.0.19. On those hosts,
Clang built the applications from LLVM IR emitted on Linux. Those jobs ran no Blood
suite. See [platform checks](platforms.md) for commands and
[Windows](windows.md) for the fallback transcripts.

The [first run](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51831722347)
failed all four final pseudo-terminal (PTY) state comparisons on macOS
ARM64. The revised observer writes and consumes a marker before taking
the baseline and checks for an empty input queue before and after each
session. All four exact comparisons passed on the next run.

Separately, the local worker and Windows fallback probes reached their
30-second limits on the first local run at `6959292`. All 235 tests
passed on an unchanged retry. No hosted job exercised a physical console.
The separate [Linux console observation](console.md) used an emulator
on a virtual display.

## Historical observations on 2026-12-23

Only Linux x86-64 ran the build, headless and benchmark checks at
`9f60a8d7` with the QUAL-002 and FLOW-003 changes. Headless counts are the full
`blood test` run, including private PTY and pipe tests. Untested means
there was no native run and no pass or skip count.

| OS | CPU | Compiler | Terminal | Build | Headless | Live console | Recovery |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ubuntu 25.10, Linux 6.17.0-41-generic | x86-64 | Blood 0.0.19, Clang 20.1.8 | WezTerm on Xvfb | Passed | 223 passed, 0 skipped, 0 refused | [Key, quiet wake and resize passed](console.md) | [Normal exit and SIGINT passed](console.md), private PTY passed |
| Linux | arm64 | Untested | Untested | Untested | Untested | Untested | Untested |
| macOS | x86-64 | Untested | Untested | Untested | Untested | Untested | Untested |
| macOS | arm64 | Untested | Untested | Untested | Untested | Untested | Untested |
| Windows | x86-64 | Untested | Untested | Untested | Untested | Untested | Untested |
| Windows | arm64 | Untested | Untested | Untested | Untested | Untested | Untested |

The Linux [session observer](../tests/terminal_session.py) passed all 13
cases. It compared termios and file status flags before and after each case
and checked exact output, including cursor and mode restoration. SIGINT
ended by signal 2 and a deliberate trap exited 101. Both restored the PTY.
The suspend case restored it before stopping and re-entered on resume.
Device loss and SIGKILL remain untested.

The [Windows probe](windows.md) passed six cases on Linux. Both simulated
Windows CPUs reported `unavailable`. The pinned wake path is unsupported
on Windows and the library selects plain output. The Linux controls checked
a key, a worker wake during quiet input, resize, wrong input and interruption.
The session guard permitted entry on macOS. That run exercised no native
macOS or Windows host.

## Repeat the Linux run

Use the [checkout setup](../README.md#run-the-example) and run from the
workspace root. The observed tools were Blood 0.0.19 (`5e13f0cd`), Clang
20.1.8, APS 0.9.0 and Python 3.13.7. The benchmark uses Blood's default
frozen build profile, with no optimisation overrides.

```sh
export BLOOD_NO_VERDICT_CACHE=1
blood pkg fetch
aps lint --strict
blood check
blood --frozen check
blood test
blood test -k event_trace
blood test -k qualification
python3 tests/consumer.py
python3 tests/terminal_session.py
python3 tests/windows_probe.py
git diff --exit-code -- package.lock
blood --frozen build qualify.main -o .blood/qualify
python3 tests/qualify.py
```

## Three matched traces

Each [workload](../examples/qualify/main.blood) starts with an 80 × 12
grid and a fresh encoder. Forty ticks advance virtual time from zero
in 16 ms steps without real-time pacing. Keys arrive before the tick.
The [frame tests](../examples/qualify/trace_tests.blood) check the visible
content, selection or focus on every draw.

- **Streaming** appends a styled `sample N` on each tick and prepares and
  paints the growing text with `Pretext`. A new row starts every five samples.
- **Scrolling** starts with 52 records and record 11 selected, counting
  from zero. Each Down key advances `LogPanel` by one row.
- **Overlay** alternates Enter and Escape. An `OverlayStack` opens a
  40 × 8 confirmation form and restores the underlying input and cursor
  on dismissal.

The [observer](../tests/qualify.py) runs each trace twice in separate
processes. It reports the first run and requires the second to match every
frame length and the entire stdout byte stream. Missing samples, invalid
measurements, a failed child or a ten-second process timeout fail the run.

## One Linux observation

AMD Ryzen 7 5800X, shared host, stdout pipe. Times and memory vary with
load. These observations set no performance threshold.

| Trace | Frames | Median µs | p95 µs | ANSI bytes | Idle ms | Idle CPU ms | Peak KiB | Process ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Streaming | 40 | 7.035 | 14.720 | 425 | 1000.669 | 0.017 | 2388 | 1002.951 |
| Scrolling | 40 | 5.210 | 7.270 | 3964 | 1000.537 | 0.018 | 2356 | 1001.903 |
| Overlay | 40 | 9.400 | 11.850 | 13480 | 1000.302 | 0.013 | 2352 | 1002.029 |

- **Frame time** uses monotonic `std.perf.now_ns()` around buffer reset,
  input, tick, draw, `terminal.diff` and the stdout write. It includes the
  first paint and excludes startup, setup and reporting. The median averages
  ranks 20 and 21. Nearest-rank p95 is rank 38.
- **Bytes** count actual ANSI output captured on stdout across all 40 frames.
  Timing data travels on stderr. No emulator or screen refresh was measured.
- **Idle time** covers a separate one-second `EventPump.wait` on an empty
  queue after the frames. The [idle probe](../examples/qualify/idle.blood)
  reads Linux's process CPU clock around the monotonic wait measurement.
  CPU includes all threads and the cost of the clock reads.
- **Peak RSS** is the executable's Linux `VmHWM` from `/proc/self/status`
  after the wait and pump cleanup, before final reporting. The example
  uses `.Fs` for this read and a private `clock_gettime` binding for CPU.
  This avoids including the Python launcher's pre-exec memory peak.
  RSS cannot establish allocation counts.
- **Process time** runs from immediately before launch through exit and
  pipe collection. It includes startup, setup, frames, instrumentation,
  idle wait and teardown. The separate replay is excluded.
