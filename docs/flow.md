# Layered graph layout on an 80 × 24 terminal

**Defer the viewer layout decision.** Four of the five standard frames
preserve readable labels and directed paths. The fifth loses the end of a
long identifier. Breaking it at grapheme boundaries before layout recovers
all of its text in a sixth comparison. That makes Mermaid with bounded
label wrapping worth testing on larger graphs. There is no evidence here
that replacing its layered layout would help.

[FLOW-001](../plans/verification/FLOW-001.md) is a headless experiment.
Interactive parity with the [Rust flow viewer](https://github.com/eddacraft/eddacraft-tui/tree/694ef32d9cdef586d4d8a3bcb242318320c90c07/src/flow)
remains **Missing**. FLOW-002 and FLOW-003 stay Draft. Before selecting
a layout, check whether the extra rows from wrapping fit nested and
branching graphs, how narrow views expose off-screen text, and whether
readers can follow denser routes. QUAL-001 owns the feasibility review
and QUAL-002 owns platform measurements.

## What the grid shows

Each linked frame starts with its case, dimensions and graph counts.
The next line records defects. Each subsequent `|` introduces one captured
row with trailing blanks omitted. The [tests](../examples/graph_probe/probe_tests.blood)
compare two fresh captures with each other, including cell widths and
styles, then check both transcripts against the saved frame. They also
check node keys, dense IDs, directed endpoints, group parentage, finite
geometry and both halves of wide cells.

| Frame | Nodes / edges / groups | Shared cells | Unrelated node cells | Label crossings | Incomplete labels |
| --- | --- | --- | --- | --- | --- |
| [Diamond](../tests/fixtures/graph/diamond.frame) | 4 / 4 / 0 | 0 | 0 | 0 | 0 |
| [Cycle](../tests/fixtures/graph/cycle.frame) | 3 / 3 / 0 | 0 | 0 | 0 | 0 |
| [Two components](../tests/fixtures/graph/components.frame) | 4 / 2 / 0 | 0 | 0 | 0 | 0 |
| [Nested groups](../tests/fixtures/graph/nested.frame) | 3 / 2 / 2 | 0 | 0 | 0 | 0 |
| [Unicode identifier](../tests/fixtures/graph/unicode.frame) | 2 / 1 / 0 | 0 | 0 | 0 | 1 |
| [Same identifier, pre-wrapped](../tests/fixtures/graph/wrapped.frame) | 2 / 1 / 0 | 0 | 0 | 0 | 0 |

The diamond splits and rejoins. The cycle's return path runs to the right
of B and points up into A. The two left-to-right chains remain separate.
In the nested case, B's path to C crosses the inner group boundary as
expected. Rounding puts the Inner title on its dotted border. It remains
readable. The outer border reaches row 23. The scene is 395.9 points tall,
so some bottom padding falls beyond the grid.

The Unicode label occupies 86 cells, or 688 points. Its 720-point node
starts at x = 20. Centring puts the text at x = 36, which rounds to
column 5. Only 75 cells remain. Even at column zero the full line would
overflow. The scene preserves the identifier, and the fixed viewport clips
it. Rounding alone cannot explain or repair the loss. Mermaid's word
wrapping leaves this unbroken identifier intact.

For comparison the probe inserts Mermaid `<br>` breaks between graphemes
with a 17-cell line budget. This deliberately places a potential break
inside the last joined emoji. Actual line advances are 17, 17, 17, 17,
16 and 2 cells. The final emoji moves intact to the last line. Joining
the six strings reproduces the original identifier. The scene changes
from 760 × 184 to 208 × 264 points, with the A → B edge intact. This is
one generated string and one width. The experiment leaves the choice of
a wrapping budget for a real viewport open.

## Conversion and counting

The [probe](../examples/graph_probe/main.blood) uses Blood v0.0.19's
[Mermaid package](https://github.com/anomalyco/blood/tree/v0.0.19/pkg/mermaid)
through `parse_with_limits` and `layout_with`. The text measurer uses
`str_width()` with 8 points per column and 16 per row. Tests check the
advance against a real Unicode grid for 界, é and 👩‍💻. The probe disables
auto-turn, uses 16 points of vertical node padding and 48 points between
ranks, and leaves the scene at its original scale.

The [rasteriser](../examples/graph_probe/raster.blood) rounds each nonnegative
coordinate to the nearest cell, with half steps rounded up. It draws
group and node outlines, interpolates between rounded edge waypoints one
step per cell on the longer axis and places arrows at destinations.
It paints labels last and calls [frame capture](frames.md).

A separate record keeps the first edge and its endpoint at each cell
across paint passes. Each counter counts a cell at most once. Shared cells
exclude common ports on the same node. Node hits include boundaries of
nodes unrelated to the edge. Label hits include both cells of a wide glyph.
The probe counts a label once if any expected line is absent or clipped
in the final capture. These counts cannot establish visual clarity.
Synthetic checks include an isolated crossing, a shared port, overlapping
routes through an unrelated node and a wide label, a missing label and
a crop through a wide glyph. No frame contains a broken continuation.

## Bounds and observations

The parser uses a four-node cap. Four isolated nodes pass and five yield
`LimitExceeded` of kind `Nodes`. Other configured limits are 262,144 input
bytes, 1,500 edges, 200 subgraphs and nesting depth 8. The fixed grid
holds 1,920 cells. Rendered inputs reach 152 bytes, four nodes, four
edges, two groups and depth two. Those maxima occur in different cases.

The following observations used an AMD Ryzen 7 5800X, Ubuntu 25.10,
Linux 6.17.0-41-generic x86-64, Python 3.13.7, Blood 0.0.19 and Clang
20.1.8. The binary used the default frozen build mode. Each row reports
the elapsed range and highest peak RSS across three fresh processes.

| Case | Elapsed ms | Peak RSS KiB |
| --- | --- | --- |
| Diamond | 0.806–1.274 | 13,636 |
| Cycle | 0.759–0.783 | 13,636 |
| Two components | 0.741–0.757 | 13,636 |
| Nested groups | 0.877–0.982 | 13,636 |
| Unicode identifier | 0.795–0.859 | 13,636 |
| Pre-wrapped identifier | 0.820–0.874 | 13,636 |

The [observer](../tests/observe_graph.py) uses a monotonic clock, a
Linux process file descriptor and `wait4`. It includes launch, parsing,
layout, painting, capture, transcript output and process exit. Compilation
and comparison with the saved transcript are outside the interval. Each
run must exit successfully within 30 seconds, match its case and frame,
and return positive readings. Peak RSS can include memory inherited at
launch. These whole-process readings establish neither layout allocation
cost nor a latency target or maximum feasible graph size.

## Reproduce

From the repository root with the [pinned tools](../README.md#run-the-example),
run the following on Linux with Python 3.11+ and `pidfd_open` support.

```sh
export BLOOD_NO_VERDICT_CACHE=1
blood pkg fetch
blood check
blood --frozen check
blood test -k graph_probe
blood --frozen build graph_probe.main -o .blood/graph-probe
python3 tests/observe_graph.py .blood/graph-probe
GRAPH_CASE=unicode GRAPH_GEOMETRY=1 .blood/graph-probe
```

To refresh frames after an intentional change, inspect the geometry and
review the diff before accepting any new counts or missing text.

```sh
unset GRAPH_GEOMETRY
for name in diamond cycle components nested unicode wrapped
do
  GRAPH_CASE="$name" .blood/graph-probe > "tests/fixtures/graph/$name.frame"
done
git diff -- tests/fixtures/graph
blood test -k graph_probe
```
