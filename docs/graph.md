# Navigate a flowchart

The [graph example](../examples/graph/main.blood) opens a four-node
diamond. Press Tab twice to select B, then Enter to centre its label.
Click C to select it or drag its box to move it. Press `f` to fit the
diagram again. On a successful interactive exit the example prints the
selected key if there is a selection. A pipe gets a plain 80 × 24
transcript without terminal controls.

From a [configured checkout](../README.md), run the following.

```sh
blood pkg fetch
blood check
blood --frozen build graph.main -o .blood/graph
.blood/graph
```

| Input | Result |
| --- | --- |
| Tab or Shift+Tab | Select the next or previous node in diagram order, wrapping at the ends |
| Enter | Centre the selection at 1:1 |
| Arrow keys or h, j, k, l | Move the drawing one cell left, down, up or right |
| `+` or `-` | Double or halve the scale around the translated graph origin |
| `f` | Resume automatic fit |
| Left click or drag | Select a node, move it, or pan by dragging the background |
| `q`, Escape or Ctrl+C | Exit the example and restore the terminal |

## Embed the graph

Declare Mermaid in the [consumer manifest](../examples/graph/package.blood)
to handle `mermaid.Error`. The library uses Blood 0.0.19's layout engine
without additional capabilities. Keep one graph across frames. This
example requests a readable C before the first draw.

```blood
let graph = eddatui.Graph.new("flowchart TD\nA --> B\nA --> C\nB --> D\nC --> D")?
let grid = terminal.new_grid(80, 24)
let pane = terminal.rect(3, 2, 24, 8)
let found = graph.zoom_to_read("C", pane)
graph.draw(mut grid, pane, eddatui.Theme {})
```

Pass `KeyAction` values to `graph.key(action)` and decoded mouse events
to `graph.pointer(mouse)`. Forward releases even outside the pane.
`graph.hit(col, row)` uses zero-based **grid** coordinates and the boxes,
camera and safe row spans from the last draw. It returns the last painted
node's key when boxes overlap. Draw after changes before testing the new
geometry. `graph.selected()` returns a key, independent of the label.
Selection uses the theme's bold accent. Outlines and labels use foreground,
groups use muted and directed routes use info.

The first nonempty draw chooses the largest fitting scale up to 1:1,
preserving the layout origin where possible. The available scales are
⅛, ¼, ½, 1 and 2. Below 1:1 the overview hides text. A very small pane
still crops the overview at ⅛. `graph.pan(dx, dy)`, `graph.zoom(closer)`,
a drag or `graph.zoom_to_read(key, pane)` turns off automatic fit.
Manual camera offsets survive a resize. A missing key returns false and
leaves the camera and selection intact. `graph.fit()` enables automatic
fit on the next draw. It retains node movements.

For interactive use, call `eddatui.graph_session(mut state, run)` at the
application boundary. This uses the [session owner](session.md) with
mouse reporting enabled. The callback receives mutable borrows of state
and host. Return true for success or false for failure. In either case
the wrapper closes the host and returns `.Closed { ok, code }` with the
callback result and close status. Check both. The `.Plain` and
`.Failed { code }` paths never invoke the callback. In particular,
attempted entry inside an existing session leaves the owner in control.
Grid rendering and hit testing have no terminal side effects.

Use [graph history and detail](history.md) to drill down into another
page, return to the saved camera, review a refresh, follow dependencies
or hide and expand nodes. These are application APIs. The four-node
example above keeps its original input bindings.

## Bounds and evidence

The viewer accepts up to **250 nodes per page** before folding or elision.
Both `Graph.new` and `graph.rebuild` report Mermaid's `LimitExceeded`
with kind `Nodes` and limit 250 for a 251st node. Other bounds still apply.
The parser allows 262,144 input bytes, 1,500 edges, 200 subgraphs and
nesting depth 8. Layout allows 3,000 dummy nodes for long edges and
1,000,000 points per canvas dimension. A diagram within the node budget
can still exceed layout or label limits. The separate feasibility probe
keeps its original limits, including 12 nodes for its
[camera checks](../examples/graph_probe/camera_tests.blood).

The [scale tests](../pkg/eddatui/graph_scale_tests.blood) use a connected
250-node, 250-edge directed acyclic graph with a fork, a join and a long
tail. Even at ⅛ scale the 70 × 40 pane crops the graph. Zooming to
`N249` makes its label readable and clickable at 1:1. The renderer clips
routes to the visible pane while still visiting the scene on each draw.

Use rectangular nodes, ordinary directed arrows and the pinned Unicode
width policy. Node labels wrap at 17 cells between grapheme clusters.
A column and row measure 8 and 16 points. Vertical padding is 16 points.
Rank spacing rises from 48 to 160 points above four nodes to preserve
diagonal arrow directions in the
[dense comparison](feasibility.md#reuse-mermaid-with-a-bounded-canvas-in-flow-002).
Dragging translates a node, its label and its connected ports. It retains
intermediate route bends and group boundaries, so manual placement can
cause overlaps. General Mermaid styling, automatic collision repair,
arbitrary input, live emulator appearance and throughput are unqualified.

The [interaction tests](../pkg/eddatui/graph_tests.blood) compare the
[probe frames](flow.md) including both dense canvases, using the wrapped
reference for the long identifier. They check camera transitions, clipped
wide cells and keyboard and pointer selections at known coordinates.
The [session observer](../tests/terminal_session.py) checks exact mode
transcripts, termios and descriptor flags on private Linux PTYs. The
[example observer](../tests/graph_example.py) also sends a queued Tab
after quit to check that input dispatch stops.

```sh
export BLOOD_NO_VERDICT_CACHE=1
blood test -k graph_interaction
blood test -k graph_history
blood test -k graph_scale
blood test -k graph_probe
python3 tests/terminal_session.py -k graph
python3 tests/graph_example.py .blood/graph
```
