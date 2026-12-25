# Matched Blood and Rust frame measurements

The [observer](../tests/compare.py) runs the [Blood qualification
example](../examples/qualify/main.blood) and a [Rust consumer](../tests/compare.rs)
on Linux x86-64. It measures each implementation's cost for the same input.
The widgets and ANSI encoders produce different output.

## Reproduce

Use Blood 0.0.19, Clang 16 or later, Python 3.11 or later, Rust 1.88
or later and Cargo. Set `BLOOD_CC` to the Clang executable. From the
Blood checkout, point `EDDACRAFT_TUI` at a clean clone of the public
[eddacraft-tui revision](https://github.com/eddacraft/eddacraft-tui/tree/694ef32d9cdef586d4d8a3bcb242318320c90c07).

```sh
export EDDACRAFT_TUI=/path/to/eddacraft-tui
export BLOOD_NO_VERDICT_CACHE=1
blood pkg fetch
blood check
blood --frozen check
python3 tests/compare.py
```

The observer builds `qualify.main` with `--frozen --release`. The
[reference builder](../tests/reference.py) checks the Rust revision
and builds a temporary crate with Cargo `--locked --release` and the
[pinned dependencies](../tests/reference/Cargo.lock). The first build
needs a populated Cargo cache or registry access.

## What each trace draws

Each process starts with an 80 × 12 grid. Forty ticks advance virtual
time from zero in 16 ms steps with no pacing. The first frame includes
the first update. The key traces use press events without modifiers.

- **Streaming** appends styled `sample N` text, starting a row every five
  samples. Blood uses `Pretext` and Rust uses `PretextState` and
  `PretextWidget`. The visible text matched in all frames. Rust also
  applied bold to the information colour.
- **Scrolling** starts with 52 information records, empty timestamps
  and sources, and record 11 selected. Each Down advances `LogPanel`
  once. Rust always reserves a row for its title, so this comparison
  gives Blood the same `Logs (52)` title above 11 records. The first
  frame shows records 2–12 and the last shows 41–51. Rust prints a
  hyphen separator even with empty metadata. Blood omits it. The
  [standalone qualification](qualification.md) keeps its 12 record rows.
- **Overlay** alternates Enter and Escape on a Profile form with a Name
  input set to Kim. Both use `OverlayStack` with a centred 40 × 8 Review
  panel asking `Save profile?`. Blood forms draw shortcut hints for the
  active control and show `[Yes] No`. The Rust consumer composes
  `TextInput` and `Confirm`, which shows `Yes / No (y/n)`. It has no
  separate shortcut row.

A second process replays each trace. The observer checks the rendered
rows against the expected sequence and requires the exact same stdout
bytes for each frame within one implementation. It reports cross-library
differences in text after trimming trailing spaces and separately in ANSI
bytes. Neither comparison establishes styled-cell equivalence.

## Measurement boundaries

- **Frame latency** starts before clearing the output buffer and ends
  after the stdout pipe write. It includes input, update, layout, draw,
  diff, ANSI encoding and flushing. Blood uses `std.perf.now_ns()`,
  `terminal.diff` and `Stdio.write_out`. Rust uses `Instant`, a fixed
  Ratatui viewport, `CrosstermBackend`, `write_all` and `flush`. The median
  averages ranks 20 and 21. Nearest-rank p95 is rank 38.
- **CPU** uses Linux `CLOCK_PROCESS_CPUTIME_ID` around the 40-frame
  loop, including clock reads and recording the samples in memory.
  Startup, initial state construction, printing measurements, teardown
  and replay are outside both timing boundaries.
- **Peak RSS** is the executable's Linux `VmHWM` in KiB from
  `/proc/self/status` after sample reporting. This includes startup and
  setup and excludes the Python launcher's pre-exec memory peak.
- **Bytes** count the complete stdout stream from the measured frames.
  Measurements and replay rows go to stderr. Both processes run with
  `NO_COLOR` unset. No terminal setup or restoration bytes reach the sink.

The observer rejects failed commands, timeouts, missing or invalid
samples, inconsistent byte counts and unstable replay. Its own checks
exercise truncated data, zero timing and repeated output. It prints
results only after all traces pass. Treat these as shared-host observations.
They establish no speed threshold, terminal refresh rate, idle cost or
allocation count.

## Three Linux runs

On 26 December 2026 (Perth), an AMD Ryzen 7 5800X ran Linux 6.17.0-41
x86-64 with glibc 2.42, Blood 0.0.19, Clang 20.1.8, Rust and Cargo 1.100.1,
and Python 3.13.7. Each range gives the smallest and largest observation
across three successive runs of the command above. Each run measured
40 frames per row. The byte count stayed constant.

| Trace | Library | Median (µs) | p95 (µs) | CPU (ms) | Peak RSS (KiB) | Bytes |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Streaming | Blood | 5.560–20.645 | 25.740–42.690 | 0.310–0.457 | 2332–2400 | 425 |
| Streaming | Rust | 24.675–38.430 | 33.860–51.680 | 1.073–1.534 | 2796–2804 | 2854 |
| Scrolling | Blood | 8.820–23.960 | 13.570–31.010 | 0.416–0.555 | 2296–2364 | 3972 |
| Scrolling | Rust | 35.700–51.745 | 76.090–483.080 | 1.503–1.757 | 2804–2880 | 7641 |
| Overlay | Blood | 11.775–13.735 | 16.310–18.761 | 0.513–0.595 | 2288–2352 | 13480 |
| Overlay | Rust | 33.455–61.885 | 43.400–158.170 | 1.382–1.768 | 2740–2744 | 16700 |

Blood recorded a lower median and wrote fewer bytes in all three traces
on this host. The differences in decorations and text change the work per
frame. The timing ranges include scheduling delays.
