# Edit text between read-only lines

Create an [editor](../pkg/eddatui/editor.blood) from UTF-8 text. The
optional second and third arguments count protected lines at the start
and end. Both default to zero. An empty document has one empty line and
a final newline adds an empty line.

```blood
let editor = eddatui.Editor.new("header\nabc\r\ntail", 1, 1)
assert editor.line_count() == 3 && editor.editable(1)
let end = eddatui.EditorPoint { line: 1, column: 3 }
editor.select(end, editor.cursor())
editor.handle(.Paste { text: "李b" })
assert editor.content() == "header\n李b\r\ntail"
assert editor.dirty() && !editor.saved()

let grid = terminal.new_grid(10, 3)
editor.draw(mut grid, terminal.rect(0, 0, 10, 3))
let frame = eddatui.capture(grid, "editor")
assert frame.cursor_visible && frame.cursor_col == 6 && frame.cursor_row == 1
```

## Navigation and selection

The cursor starts at the first line after the leading context, clamped
to the document. Lines and grapheme columns are zero-based. Navigation
can enter protected context. Use `set_cursor(line, column)` to reposition
the caret or `select(anchor, caret)` to select a half-open range in either
direction. Both endpoints clamp to the text. An edit requires both
endpoints on editable lines, even for a join. Rejected edits keep the
selection, cursor, text and save state.

Use editing mode in [Screen](events.md). Pass each owned event to
`editor.handle(move event, page_rows)`, supplying the visible editor height
for Page Up and Page Down. The default is one row. Arrow keys move by
grapheme or line. Home and End move within a line. Movement clears a
selection. Typing, Enter and paste replace it. Backspace and Delete
erase the selection, or one adjacent grapheme or line break.

Enter splits using the first line ending in the original document,
defaulting to LF. The trailing fragment keeps its original ending.
Paste preserves the supplied LF and CRLF endings. A lone carriage return
is text. Joining two lines discards the break between them.

## Display

Pass the new pane to `draw` on resize. Drawing follows the caret without
changing editor state. Pass `false` as the third argument to hide the
one-based line numbers. They also disappear when the gutter would leave
no text cells. Optional theme and colour depth arguments follow that flag.
Protected lines use the muted colour. Terminal controls appear as replacement
characters. Horizontal scrolling and clipping preserve whole graphemes.

## Save and retry

The editor needs no file access. Supply a mutable application-owned
destination and a callback taking that destination and the complete
document, including protected lines. Return `.None` for success or
`.Some(error)` with your own error type. The destination must satisfy
`std.Storable`. Here an in-memory destination records each attempted write.

```blood
@derive(Eq)
priv enum SaveProblem { Denied { detail: str } }

priv struct Storage {
    content: str = "",
    writable: bool = false,
}

priv fn persist(mut target: Storage, content: str) -> Option<SaveProblem> {
    target.content = content.clone()
    if !target.writable { return .Some(.Denied { detail: "locked" }) }
    .None
}
```

```blood
let storage = Storage {}
assert editor.save(mut storage, persist) == .Some(.Denied { detail: "locked" })
assert storage.content == editor.content() && editor.dirty()
storage.writable = true
assert editor.save(mut storage, persist) == .None
assert editor.saved() && !editor.dirty()
```

Both flags start false. Editing marks the document dirty and clears
`saved()`. A failed callback returns its error and leaves both flags,
cursor and bytes unchanged. The application owns persistence, including
any filesystem access and recovery from partial writes.
