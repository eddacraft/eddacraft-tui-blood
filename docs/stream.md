# Replay a ship’s log

The [stream example](../examples/stream/main.blood) prints six headless
frames from the Kestrel. Watch the wind panel change sides and the log
wrap around it when the screen narrows. The transcript includes the
actual number of width queries and layout passes on each draw.

After the [checkout setup](../README.md#run-the-example), run these
commands from the workspace root.

```sh
export BLOOD_NO_VERDICT_CACHE=1
blood check
blood test -k streaming_replay
blood --frozen build stream.main -o .blood/stream
.blood/stream
python3 tests/observe_stream.py .blood/stream
```

The fifth frame looks like this.

```text
# 4  shrink  36x8  |  width queries 0  |  layouts 1
[■] eddacraft > Kestrel
+------------+ 06:00  Leaving the
| WIND  8 kn | harbour under a clear
+------------+ sky.
06:15  A pod of dolphins off the
bow!

Ship's log     [■] e d d a c r a f t
```

## One trace, two ways to draw it

The [screen](events.md) ticks every 450 virtual seconds starting at zero.
The first tick adds a 45-character departure message. The second redraws
without changing the log. At 900 seconds the feed appends a newline and
a 37-character sighting in green. The next three ticks follow a left
arrow, a resize from 60 × 9 to 36 × 8 and a resize back to 60 × 9.
No real waits or terminal session are needed.

The [shell](shell.md) reserves the top and bottom rows. The wind panel
and its gutter occupy 15 columns on the first three content rows.
The cached path keeps one [Pretext](layout.md) and appends each chunk
once. The fresh path rebuilds the styled input from the virtual schedule at
every tick and starts with an empty layout cache. Both call `prepare`
during update and `paint` during draw. The [tests](../examples/stream/replay_tests.blood)
compare all captured cells, styles, focus and cursor state on every tick.
They also check the expected text and panel positions and repeat the trace
from a new screen.

## One Linux observation

The [observer](../tests/observe_stream.py) runs the
[benchmark](../examples/stream/benchmark.blood) on Linux with Python 3.11+
and `pidfd_open`. One process runs 30 pairs of traces, alternating which
mode runs first. Each pair starts with new screens and grids. The observer
requires 180 equal frame pairs, matching dimensions and work counts, and
positive durations. A mismatch, missing sample or 30-second timeout
reports an incomplete observation and exits with an error.

This run used an AMD Ryzen 7 5800X, Ubuntu 25.10, Linux 6.17.0-41-generic
x86-64, Python 3.13.7, Blood 0.0.19 and Clang 20.1.8. The command above
uses the default frozen build profile. Each mode has 30 samples per row.
Work columns show **width queries / layout passes** per frame. Timing
columns show **median / nearest-rank p95** in microseconds.

| Event | Grid | Cached work | Fresh work | Cached µs | Fresh µs |
| --- | --- | --- | --- | --- | --- |
| Cold | 60 × 9 | 45 / 1 | 45 / 1 | 3.455 / 4.270 | 3.490 / 7.890 |
| Warm | 60 × 9 | 0 / 0 | 45 / 1 | 1.740 / 2.090 | 3.280 / 6.900 |
| Append | 60 × 9 | 37 / 1 | 82 / 1 | 3.530 / 4.210 | 4.705 / 5.980 |
| Move | 60 × 9 | 0 / 1 | 82 / 1 | 2.585 / 3.440 | 4.780 / 5.960 |
| Shrink | 36 × 8 | 0 / 1 | 82 / 1 | 3.800 / 4.640 | 5.870 / 7.520 |
| Expand | 60 × 9 | 0 / 1 | 82 / 1 | 4.515 / 9.400 | 6.485 / 9.860 |

The warm frame still repaints the grid. Width queries count only prepared
text measurement. The newline costs no query. Moving and resizing reuse
all 82 measurements but change where the words fit.

The monotonic frame timer uses `std.perf.now_ns()` around input routing,
grid resize when needed, tick, layout and draw. It excludes startup, screen
construction, capture, comparison and output. Cold means an empty text
cache. The process took 8.400 ms including startup and peaked at 13,840 KiB
RSS according to Linux `wait4`. That peak includes both modes and the
captured frames. It cannot isolate memory by mode or show allocations per
frame. These short synthetic runs on a shared host have no speed threshold.
They exclude live terminal I/O and make no timing claim for other systems.
