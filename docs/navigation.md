# Keep a selection as rows change

Store the widget in application state. Use a unique, stable string ID per
record. Labels may repeat. Call `replace` with a fresh snapshot when rows
are inserted, removed or edited. Duplicate IDs reject the whole snapshot
and leave the widget unchanged.

Each widget exposes `visible_count()`, `id_at(index)`, `select(index)` and
`selected_id()`. These indices are zero-based positions after sorting,
expansion or filtering, before scrolling. Selection starts at the first
row and clamps to the last. An empty collection has no selected ID.

## Tables

The [table](../pkg/eddatui/table.blood) reserves one header row, shares
width equally between displayed columns and requires one cell per header.
Each non-final column with two or more cells leaves its last cell blank
to separate long values from the next column.
Sorting uses lexical order with input order for ties in both directions.
The active sort persists across replacements.

```blood
let table = eddatui.data_table(["Name", "Team"])
assert table.replace([
    eddatui.TableRow { id: "1", cells: ["Anne", "red"] },
    eddatui.TableRow { id: "2", cells: ["Bo", "blue"] },
])
assert table.sort(1, .Asc)
assert table.id_at(0) == .Some("2")
assert table.selected_id() == .Some("1")
```

Tables and trees wrap on `move_up()` and `move_down()`. Removing the
selected record selects the row at the old position, clamped to the last.

## Trees

The [tree](../pkg/eddatui/tree.blood) takes a flat preorder list. Start
each root at depth zero and increase depth by at most one per step.
Connecting and dropping nodes requires no recursive calls. The tree
remembers expanded branches by ID across replacements. Use `expand_all()`
to open a deep tree in one update. Collapsing an ancestor selects the
closest visible ancestor of a hidden selection.

```blood
let tree = eddatui.tree()
assert tree.replace([
    eddatui.TreeNode { id: "build", label: "build" },
    eddatui.TreeNode { id: "tests", label: "tests", depth: 1 },
])
assert tree.expand("build")
tree.move_down()
assert tree.collapse("build")
assert tree.selected_id() == .Some("build")
```

## Logs

The [log panel](../pkg/eddatui/log.blood) starts with all levels enabled.
`toggle_level(.Debug)` hides debug entries until toggled again. Search
trims the query and matches a substring of the message, source, timestamp
or ID ignoring ASCII case. Matching text in displayed fields is underlined.
Use `set_search("")` to clear search. If the selection disappears, the
first matching entry becomes selected unless following the tail.

```blood
let logs = eddatui.log_panel()
logs.jump_to_bottom()
assert logs.append(eddatui.LogEntry { id: "e1", level: .Warn, message: "retry" })
logs.scroll_up()
assert logs.append(eddatui.LogEntry { id: "e2", level: .Info, message: "retry complete" })
logs.set_search("retry")
assert logs.selected_id() == .Some("e1") && !logs.following()
let grid = terminal.new_grid(32, 4)
let pane = terminal.rect(0, 0, 32, 4)
assert logs.draw(mut grid, pane, eddatui.Theme {}, .TrueColor) == 2
```

Only `jump_to_bottom()` enables following. `scroll_up()`, `scroll_down()`
and `select(index)` stop following even at the end of a short list.
`next_match()` and `prev_match()` wrap, stop following on movement and
return false for an empty result. Appending indexes only the incoming
entry. The caller controls retention by replacing the snapshot.

## Rendering

All three widgets use the same `draw` signature. Draw returns the number
of data rows painted. It clears vacant cells, protects wide glyphs that
cross pane or clip edges, and leaves widget state unchanged. The viewport
starts at the top until the selection would fall below the last body row,
then shifts just enough to reveal it. An outer clip masks the pane without
moving the viewport.

Only rows inside the visible pane are formatted. Replacing, sorting and
filtering can process the entire collection during updates. The
[headless tests](../pkg/eddatui/nav_tests.blood) exercise 10,000 rows per
widget and a 10,000-level chain. Run `blood test -k data_navigation` from
the workspace root.
