# Preparing streamed text

Use [`eddatui.PreparedText`](../pkg/eddatui/prepared.blood) to measure UTF-8
as it arrives. Pass the grid's width method when preparing the first chunk.
The default method is Unicode. Each chunk defaults to the terminal's default
style.

```blood
let red = terminal.style_fg(terminal.ansi(terminal.ANSI_RED))
let blue = terminal.style_fg(terminal.ansi(terminal.ANSI_BLUE))
let p = eddatui.PreparedText.new("hel", grid.width_method, red)
p.append("lo", blue)
p.append("!", blue)
assert p.words.len() == 1 && p.words[0].width == 6
assert p.runs.len() == 2
```

Treat the fields as read-only. Call `p.set_method(grid.width_method)` when
the terminal changes policy. It refreshes the widths of all words and spaces
while preserving byte ranges, styles and grapheme boundaries. A resize alone
leaves these measurements valid.

- `raw` holds the original text. Each entry in `clusters` spans the UTF-8
  bytes `raw[start..end]` and gives its display width in cells.
- `runs` records the byte offset of every style change, even inside a
  combining sequence. Adjacent equal styles coalesce. Use
  `p.runs[cluster.run].style` to paint an intact cluster in its leading style.
- Each word covers content clusters in `[first, end)`. Its `width` excludes
  trailing soft whitespace, measured separately in `whitespace_width`.
  Leading whitespace occupies an empty word. Tabs have the renderer's
  width without tab-stop expansion.
- `hard_breaks` counts CR, LF and CRLF as one row break each. CR counts
  immediately, even if a later chunk completes CRLF. Each break occupies
  one zero-width cluster. `total_width` sums content and soft spaces across
  all rows.

An append checks the final grapheme for extension before measuring the
new suffix. For example, adding a combining mark extends the previous
grapheme, even across an empty chunk. A single long grapheme can therefore
be revisited multiple times. `measurements` counts calls to the toolkit's
cluster width function. Segmentation and buffer allocations are separate
work. Empty appends and unchanged width policies perform no width queries.

Run `blood test -k prepared_text` after the [checkout setup](../README.md#run-the-example).
The [tests](../pkg/eddatui/prepared_tests.blood) cover split boundaries,
style changes, width agreement with a headless grid and prefix reuse.
