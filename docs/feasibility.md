# Native Blood feasibility review

**Continue development on Linux x86-64.** The five public cases reproduced
their documented behaviour, including one clipped graph label. For
[QUAL-001](../plans/modules/08-qualification.aps.md), the decision is to
keep the shell, cached text layout, application renderers and Linux session
owner, and to try Mermaid with bounded wrapping and a camera in FLOW-002.
See [the later graph implementation](graph.md) for interaction coverage.

These runs used Ubuntu 25.10, Linux 6.17.0-41-generic, an AMD Ryzen 7 5800X,
Blood 0.0.19, Clang 20.1.8, Python 3.13.7 and APS 0.9.0. The examples use
headless grids or private pseudo-terminals (PTYs). No physical console,
other CPU architecture or other OS participated. QUAL-002 still owns native
platform qualification and measurements. QUAL-003 owns installation.

## What supports each decision?

### Keep the shell for KIT-001

The redirected [status example](../examples/status/main.blood) printed
eight rows at 80 columns. The first four were `[■] eddacraft > Status`,
`[ BLOCKED ] Blocked`, `[ ?? ] Unknown` and `[ ERR ] Failed`. Three empty
rows preceded `q quit` with the right-aligned `[■] e d d a c r a f t`.
These states stay distinct in monochrome. Reuse the [shell](shell.md)
for forms and overlays. The text transcript cannot show colour fidelity
or establish focus behaviour with an overlay open.

### Keep the text cache for KIT-003

The [streaming log](stream.md) moved the wind panel and shrank from
60 × 9 to 36 × 8 before expanding. The [observer](../tests/observe_stream.py)
reported 180 equal cached and fresh frame pairs, 30 per event. Work below
is width queries / layout passes per frame.

| Event | Cached | Fresh |
| --- | --- | --- |
| Cold | 45 / 1 | 45 / 1 |
| Warm | 0 / 0 | 45 / 1 |
| Append | 37 / 1 | 82 / 1 |
| Move, shrink and expand, each | 0 / 1 | 82 / 1 |

Reuse measured text in the log viewer. A warm draw still
repaints. All timing samples were positive. One combined process took
10.219 ms and peaked at 14,056 KiB RSS. Those totals include startup and
both modes. They cannot isolate memory per mode or predict live scrolling
cost on the 10,000-row workload.

### Continue the registry and catalogue in SPEC-004

The [weather application](../examples/weather/main.blood) drew one spec
twice at 32 × 7. Morning showed Clear, 19 °C, winds of 12 and 18 km/h,
high UV and low tide at noon. Evening showed Storm, 15 °C, winds of 45
and 53 km/h, strong gusts and heavy rain. Both the application advisory
list and its built-in children reflected the same reading. Keep the
[external renderer](components.md) and test the remaining catalogue
and breakpoints. These are synthetic readings in one layout.

### Retain the Linux session owner and test Windows separately in TERM-003

All nine [session cases](../tests/terminal_session.py) matched their wire
transcripts and restored termios and file status flags. Owner, mouse,
failed entry with retry, suspend with resume, piped stdin, piped stdout
and a dumb terminal exited 0. SIGINT terminated the child by signal 2
(Python status −2). The deliberate trap exited 101. Keep the plain path
for unsupported terminals. The [session probe](session.md) has a writable
terminal during cleanup and exercises one suspend cycle. It cannot show
how an emulator displays the output or establish recovery after device
loss or SIGKILL.

## Reuse Mermaid with a bounded canvas in FLOW-002

All 18 processes in the [original comparison](flow.md#what-the-grid-shows)
matched the six saved 80 × 24 frames. Elapsed times ranged from 1.255 to
5.934 ms, with peak RSS from 13,104 to 13,600 KiB. These are whole-process
observations on a shared host. The diamond, cycle, components, nested
groups and wrapped comparison each had zero defects. The
[raw identifier](../tests/fixtures/graph/unicode.frame) still clipped at
the right edge. All shared-cell, unrelated-node and label-crossing counts
were zero. The [wrapped frame](../tests/fixtures/graph/wrapped.frame)
preserved all 86 cells in six lines and retained the arrow.

**Vertical spacing.** The [larger inputs](../examples/graph_probe/main.blood)
use the same 17-cell wrapping budget. Each node has two lines. The first
ends at 16 cells so the joined emoji moves intact to the second. With
the original 48-point rank spacing, four diagonal arrows in the branching
case pointed sideways along the destination borders even though the
loss counters were zero. At 160 points all six enter from above. The
extra height requires a camera. Each new canvas is 64 × 56 cells and
both have zero losses, including clipping. A fixed 80 × 24 view alone
cannot show the lower ranks.

**Bounds.** Keep the original four-node parser check and five-node refusal.
For the two larger cases the parser and layout each accept 12 isolated
nodes and reject 13. The probe explicitly checks node count before layout.
Blood 0.0.19 accepted a pre-parsed 13-node diagram with only the style
limit set. The boundary test covers admission only. Each new rendered
case has six nodes, six edges and generated labels. Arbitrary Mermaid
input, wider fan-out and scalability remain untested.

### Trace the routes

Coordinates below are zero-based (column, row) from each saved canvas.
Ignore the two header lines and the leading `|` before each row. Follow
each shaft from its source border to the indicated `v`. In the enclosed
case the two vertical shafts cross the dotted bottom of Inner at row 24.
A, B and C are inside Inner. All six are inside Outer. Since Blood
0.0.25 the Inner title sits one row below its dotted top border.

| Edge | [Branches](../tests/fixtures/graph/branches.frame) | [Enclosed](../tests/fixtures/graph/enclosed.frame) |
| --- | --- | --- |
| A → B | (22,5) → (14,15) | (27,9) → (19,19) |
| A → C | (27,5) → (35,15) | (32,9) → (40,19) |
| B → D | (13,19) → (13,29) | (17,23) → (17,35) |
| C → E | (37,19) → (37,29) | (42,23) → (42,35) |
| D → F | (14,33) → (22,43) | (19,39) → (27,49) |
| E → F | (35,33) → (27,43) | (40,39) → (32,49) |

### Recover the labels

The [camera tests](../examples/graph_probe/camera_tests.blood) read the
rendered clusters back from the canvas and translated 24 × 8 crops.
At (0,0) the enclosed view shows both group titles. Neither initial view
shows a complete node label. Each origin below puts the corresponding box
one cell in from the left and top, with both lines readable.

| Canvas | A | B | C | D | E | F |
| --- | --- | --- | --- | --- | --- | --- |
| Branches | (14,0) | (2,14) | (26,14) | (2,28) | (26,28) | (14,42) |
| Enclosed | (18,4) | (6,18) | (31,18) | (6,34) | (31,34) | (18,48) |

In Branches, C's second line begins with 👩‍💻 at (30,17). Crops at (31,14)
and (7,14) cut opposite halves. Copying cells directly left broken
continuations. The [crop](../examples/graph_probe/raster.blood) now leaves
the cut cell blank on either side and keeps adjacent text intact.

Test selection, hit coordinates, resize, fit and zoom in FLOW-002 before
adding history in FLOW-003. These fixed translations provide no evidence
of live navigation. The [roadmap](../plans/index.aps.md) has a viable next step
for each reviewed feature. The later [image probe](image-probe.md) informed the separate
[transport experiment](image-display.md).

## Reproduce the review

Use the [pinned checkout tools](../README.md#run-the-example) on Linux
with Python 3.11+ and `pidfd_open`. Run from the repository root.

```sh
set -e
export BLOOD_NO_VERDICT_CACHE=1
unset GRAPH_GEOMETRY STREAM_BENCH
blood pkg fetch
aps graph
aps lint --strict
blood check
blood --frozen check
blood test -k graph_probe
blood test
python3 tests/consumer.py
for name in status stream weather graph_probe
do
  blood --frozen build "$name.main" -o ".blood/$name"
done
.blood/status </dev/null
.blood/stream
python3 tests/observe_stream.py .blood/stream
.blood/weather
python3 tests/observe_graph.py .blood/graph_probe
for name in branches enclosed
do
  GRAPH_CASE="$name" .blood/graph_probe | cmp - "tests/fixtures/graph/$name.frame"
done
python3 tests/terminal_session.py
git diff --exit-code -- package.lock
```

Use `GRAPH_CASE=enclosed GRAPH_GEOMETRY=1 .blood/graph_probe` to inspect
node boxes and waypoints in points. The [grid conversion](flow.md#conversion-and-counting)
uses 8 points per column and 16 per row. Compare timing and RSS for
completeness only. Recheck any changed route visually before accepting
a replacement frame.
