# Wrapping a feed around a panel

Keep a [Pretext](../pkg/eddatui/pretext.blood) alongside the screen state.
Give it ownership of the [prepared text](prepared.md) once. Each draw clips
the pane to the grid, lays out the feed if needed and repaints free cells.

```blood
let grid = terminal.new_grid(24, 6)
let pane = terminal.rect(0, 1, 24, 4)
let panel = eddatui.Exclusion.rect(16, 0, 8, 3)
let text = eddatui.PreparedText.new("Feed ready", grid.width_method)
let view = eddatui.Pretext.new(move text)
assert view.draw(mut grid, pane, [panel]) is .None
view.append("\nConnected", terminal.style_fg(terminal.ansi(terminal.ANSI_GREEN)))
assert view.draw(mut grid, pane, [panel]) is .None
assert view.passes() == 2
```

Coordinates are zero-based and relative to the pane. The panel above starts
on grid row 1. Its eight columns are reserved on the first three pane rows.
Use `Exclusion.circle(x, y, radius)` for a circle in cell coordinates. Each
row rounds the circle's intersection outwards. Tangency excludes no cells.

## Wrapping and overflow

[Row bands](../pkg/eddatui/exclusion.blood) begin after the union of
exclusions touching the left edge and end at the next exclusion or the
pane's right edge. Only this first gap takes text. Painting clears every
free gap to default blanks so shrinking text and moving panels leave no
old text behind. The panel owner paints the reserved cells. Paint the
panel first when moving it across existing wide glyphs. If a glyph still
straddles an exclusion or clip edge, painting protects the entire glyph
and clips new text there.

A word that cannot fit beside the previous word starts on a fresh row.
A longer word splits only between clusters. A wide glyph skips rows until
it fits. Soft spaces advance the column and hard breaks advance the row.
`draw` returns `.Some(i)` when the row budget runs out, where `i` indexes
the first incompletely placed word. It returns `.None` for a complete fit
or empty input. Resizing can reveal the rest of a partially displayed word.

For positions alone, call [`eddatui.layout(p, cols, rows, zones)`](../pkg/eddatui/layout.blood)
with the prepared buffer and two `u16` dimensions. Each run includes its
column, row, width, style and byte range `p.raw[run.start..run.end]`.
Read these ranges against the same unchanged input.

## Repeated draws

Use `view.prepare(pane, zones, method)` during update if the paint callback
borrows screen state read-only. Pass an already bounded pane. Preparation
returns the same overflow indicator as `draw`. Call
`view.paint(mut grid, pane)` on each redraw. It returns false without
painting if preparation is missing or stale, the clipped dimensions differ
or the grid uses another width method.

A warm draw compares dimensions, width method and the ordered list of
shapes. Moving the pane alone can reuse the layout. Nonempty appends and
`view.replace(move text)` invalidate it. A width-method change also
refreshes the measurements. `view.passes()` counts layout computations
since construction. `view.measurements()` reports the current prepared
buffer's width queries, including those before transfer. Replacing that
buffer switches to the new buffer's counter. These counts exclude the
grid's own work while painting.

Run `blood test -k pretext_layout` after the [checkout setup](../README.md#run-the-example)
for the [grid and cache tests](../pkg/eddatui/layout_tests.blood).
