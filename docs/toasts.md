# Show notifications above a form

Keep the [overlay stack](../pkg/eddatui/overlay.blood) in application
state. Push notifications during updates and redraw the stack each frame.

```blood
let form = eddatui.Form.new("Settings")
form.input("name", "Name", "")
let panes = eddatui.OverlayStack.new(move form)
panes.toasts.placement = .BottomRight
panes.toasts.width = 24
panes.toasts.gap = 1
panes.toasts.set_limit(.Some(3))
panes.toasts.push(eddatui.Toast { message: "Saved", severity: .Success })
panes.toasts.push(eddatui.Toast { message: "Syncing", icon: .Some("↻") })

let grid = terminal.new_grid(60, 12)
let area = terminal.rect(0, 0, 60, 12)
assert panes.draw(mut grid, area) == "name"
assert panes.toasts.dismiss(0)
assert panes.draw(mut grid, area) == "name"
```

Drawing paints the base form, notifications, then modal forms and command
palettes. Notifications never take focus or handle input. The application
chooses when to dismiss each entry. Redrawing the underlying form restores
the cells that were covered.

## Placement and retention

For a standalone [stack](../pkg/eddatui/toast_stack.blood), create
`eddatui.ToastStack.new()` and call `stack.draw(mut grid, area)` after
repainting the background. The default is `.TopRight`, 32 columns wide,
with zero gap and no retention limit. Use `.TopLeft`, `.Top`, `.TopRight`,
`.BottomLeft`, `.Bottom` or `.BottomRight`. The two centre placements
round left when the spare width is odd. Gap rows retain the background.

Entries read from oldest to newest. A top stack starts with the oldest,
clipping the last visible entry if necessary. A bottom stack fits the
newest complete entries including gaps. If the newest alone is too tall,
it fills the available height. Resizing does not discard any entries.

`len()` counts retained entries. `dismiss(index)` removes a zero-based
entry, oldest first, and returns false for an absent index.
`set_limit(.Some(n))` discards the oldest excess entries immediately and
on every push. Zero clears the stack and drops future pushes until the
limit changes. Use `set_limit(.None)` to remove the cap.

## Measuring one notification

A [toast](../pkg/eddatui/toast.blood) defaults to `.Info`. Other severities
are `.Success`, `.Warning`, `.Error`, `.Running`, `.Skipped`, `.Blocked` and
`.Unknown`. A custom icon replaces the marker and keeps its severity style.

Use `note.measured_height(width, grid.width_method)` for the height
including both borders. Pass the same width to `note.draw(mut grid, area)`.
A stack clamps the requested width to at least four columns, then to the
pane. A pane smaller than four columns or three rows draws nothing.
Measurement returns zero below four columns.

Messages preserve explicit lines and wrap by word, breaking long words at
grapheme boundaries. When a message cannot fit beside the marker, it starts
below the marker and uses the full inner width. A wide marker can itself
span several rows. A grapheme wider than an entire inner row leaves that
row blank. When height runs out, the marker takes priority and the last
visible message row ends with an ellipsis.

Run `blood test -k toast_stack` for the [headless cases](../pkg/eddatui/toast_tests.blood).
