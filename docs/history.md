# Review and refresh a graph

Use a [graph](graph.md) per page, with a stable Mermaid key for each
dependency. Two nodes may share a label. Give every node and group a
distinct key within its page. The same key on a child page has its own
state. The [consumer tests](../examples/graph/history_tests.blood)
exercise these calls from a separate package.

## Follow a dependency and return

The application maps the selection to the diagram to open. For example,
on a key press for the selected library, provide a new page that shows
its dependencies. Construct the child before calling `drill` so a parse
failure leaves the current page intact.

```blood
let history = eddatui.GraphHistory.new(eddatui.Graph.new("flowchart TD\ncli --> lib")?)
history.current.key(.Next)
history.current.key(.Next)
history.current.pan(5, 2)
history.current.zoom(true)
let saved = history.current.camera()
if history.current.selected() == .Some("lib") {
    history.drill(eddatui.Graph.new("flowchart LR\napi --> core")?)
    history.current.key(.Next)
    assert history.back()
    assert history.current.camera() == saved
    assert history.current.selected() == .Some("lib")
}
```

Draw and route input through `history.current`. Each drill retains the
whole parent scene, including selection, node movements, folds, elision,
spotlight and change markers. It freezes the camera even if the parent
was fitted. Returning never requests a fit. Call `fit()` explicitly to
resume fitting. At the root, `back()` returns false and changes nothing.
The stack retains one graph per level. Limit depth in the application
when following cyclic dependencies.

After returning, rebuilding or changing visibility, draw again before
handling pointer events. These operations discard the old hit areas and
cancel an in-progress drag.

## Refresh without losing the place

Call `graph.rebuild(source)?` to replace the current scene. The viewer
matches node movements and selection by key and preserves the camera.
Surviving group keys retain their folded state. If the selection
disappears, the first node outside a folded group in the new diagram
becomes selected. With no such node, selection is empty. An unselected
view stays unselected. Passing `""` clears the scene. A parse or layout
error leaves the entire previous page intact.

Read `graph.changes()` for the changes since the last successful rebuild.
Each `GraphChange` has a `kind` and a `from` key. For nodes, `to` is
`.None`. For edges, `to` contains the destination key. An edge from or to
a group uses the group's key. Parallel edges use their zero-based
`occurrence` within the ordered pair. Keep the order of parallel edges
stable when refreshing. A change in direction removes the old pair and
adds the new one.

Node comparison uses laid-out label lines, shape and style. Edge comparison
uses label lines, line type and arrowheads. Coordinates, group titles
and layout-only changes do not count. The list gives added and changed
nodes in current diagram order followed by removals in previous order,
then the same sequence for edges.

| Change | Sign | Theme colour | Location |
| --- | --- | --- | --- |
| Added | `+` | success | Canvas and list |
| Changed | `~` | warning | Canvas and list |
| Removed | `-` | error | List only |

Call `graph.draw_changes(mut grid, area, theme)` in a separate pane for
a clipped list with one row per change. This keeps deleted nodes out of
the current layout and hit areas. For example, `~ api -> core #2` marks
the second edge from api to core. The first edge has no suffix. Call
`graph.clear_changes()` and redraw both panes to remove the markings.

## Isolate detail

- `graph.spotlight(.Upstream)` follows incoming node edges recursively.
  `.Downstream` follows outgoing edges and `.Both` follows either direction.
  The selected node stays bold. Connected nodes and routes take the accent
  colour, with other nodes and routes muted. Hidden nodes, invisible edges
  and group endpoints do not extend the traversal. Spotlight takes priority
  over canvas change colours. Use `.Off` to reveal them again.
- `graph.collapse("Backend")` leaves the group's title and a marked outline.
  It hides descendants and routes to hidden nodes. `graph.collapsed(key)`
  reports the fold and `graph.expand(key)` reopens it. A nested group's
  own fold survives closing and opening its parent. Tab skips hidden
  nodes. Direct hits and zoom-to-read cannot select them. Hiding an
  existing selection retains its key for expansion.
- `graph.elide(3)` sets a budget of three visible boxes. Three nodes
  still show in full. With four nodes the viewer keeps two and uses one
  expansion box for the other two. It keeps the visible selection first,
  then higher degree, then lexical key. A budget of one can hide every
  node. Zero is ignored. The return value reports whether the positive
  budget hid nodes. Positive budgets persist across rebuilds and folds.
- `graph.elided()` lists represented keys in rank order. The expansion
  box occupies the first hidden node's position. It shows a count such
  as `+2` when there is space. `graph.elision_at(col, row)` tests this
  box independently of node keys. Left press expands it. For keyboard
  access, bind an action to `graph.expand_elision()`. Either cancels the
  budget and restores hidden nodes and their routes outside folded groups.

The viewer keeps the original geometry for folding and elision. Routes
to hidden nodes disappear until expansion. The [250-node page limit and
Mermaid bounds](graph.md#bounds-and-evidence) apply **before** hiding nodes.
Split larger inputs into pages before calling `Graph.new`. Spotlight
indexes visible links once per draw and follows them from the selection.

Run `blood test -k graph_scale` to check the connected 250-node case.
It compares styled frames after returning from a child and after expanding
249 hidden nodes. A rebuild adding node 251 fails with `Nodes`. Adding
13 long edges to the original 250 nodes instead exceeds the layout's
`Dummies` limit. Both failed rebuilds preserve the selection, camera,
hit areas, change list and rendered frame.

Run `blood test -k graph_history` after the [checkout setup](../README.md).
The cases compare complete styled frames across two levels of history,
exercise reordering and removal with repeated labels, restore folded
views and expand an elision by pressing a known cell.
