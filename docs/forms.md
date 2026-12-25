# Forms and overlays

Build a form in traversal order. Give each control a nonempty ID that is
unique within its form. Use a divider for a noninteractive row.

```blood
let form = eddatui.Form.new("Account")
form.input("name", "Name", "Ada")
form.divider()
form.select("plan", "Plan", ["Free", "Team"])
form.confirm("save", "Save?")
let stack = eddatui.OverlayStack.new(move form)

let grid = terminal.new_grid(64, 16)
let area = terminal.rect(0, 0, 64, 16)
let focus = stack.draw(mut grid, area)
let frame = eddatui.capture(grid, focus)
assert frame.focus == "name" && frame.cursor_visible
```

Use the content rows returned by [the shell](shell.md) for a form inside a
larger screen. Pass the same on-grid rectangle to `draw` and
`handle(move event, area)`. On resize, supply the new rectangle with the
new grid. Drawing returns the focused control ID, or `""` when none is
eligible. Optional trailing arguments to `draw` set the theme and colour
depth. The border takes one cell on every side and the horizontal padding
takes one more. The last interior row shows active shortcuts when at least
two rows fit. Short views follow focus. The input scrolls by whole graphemes.

## Routing input

Use `stack.editing()` as the edit-mode signal for [Screen](events.md).
Pass each owned `ScreenEvent` to `stack.handle` once. Process its return
value during update. Repainting leaves state unchanged.

| Focus | Input | Effect |
| --- | --- | --- |
| Any eligible control | Tab or Shift-Tab | Cycle forward or backward with wrap |
| Input or palette search | Text, paste, arrows, Home, End, Backspace, Delete | Edit a single line with Blood's text input, including literal q and space |
| Select or command list | Up or Down | Cycle choices, skipping disabled commands |
| Confirm | Space, then Enter | Toggle Yes or No, then return `.Confirmed { id, yes }`. Enter alone accepts the current choice |
| Palette | Enter | Return `.Command { id }` for the highlighted enabled match |
| Any | Escape | Return `.Cancelled` |

Other updates return `.None`. A left press focuses an eligible row or
highlights a command. Enter activates it. If an overlay is open, only that
layer receives keys, paste and pointer events. Clicks outside it do nothing.

Use `stack.base.set_available("save", .Disabled)` to mute a control,
`.Hidden` to remove its row, and `.Enabled` to restore eligibility.
Focus moves forward to the next eligible control if needed. Dividers and
empty selects never take focus. Read values with `stack.value(0, "name")`
for the base or use a higher level for an open overlay. A missing value
returns `""`. A standalone form exposes the same `handle`, `draw`, `focus`,
`editing` and `value(id)` operations, plus `help()` for the current shortcuts.

## Nesting a palette in a dialog

```blood
let review = eddatui.Form.new("Review")
review.confirm("apply", "Apply changes?")
stack.modal(move review, 48, 10)
stack.palette("search", "Commands", [
    eddatui.PaletteCommand { id: "save", label: "Save" },
    eddatui.PaletteCommand { id: "all", label: "Save all", disabled: true },
], 40, 7)
```

The last two arguments set maximum width and height for each centred
overlay. The palette matches label substrings in source order, ignoring
ASCII case. Use unique nonempty command IDs. A dash marks disabled
matches. With no eligible match, Enter does nothing. Confirmation, command
submission or Escape closes just the top layer and restores its caller's
previous focus if still eligible. Read any extra dialog values before the
closing event, since the stack discards a popped layer.

Run `blood test -k form_focus` for the [form](../pkg/eddatui/form_tests.blood)
and [nested overlay](../pkg/eddatui/overlay_tests.blood) traces.

For whole panels and custom widgets, [wrap a paint callback](wrappers.md)
to hide, dim or pad its output. Keep using form availability for focus and
input routing.
