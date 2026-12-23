# Drawing a text banner

Pass a dedicated rectangle to [`eddatui.render_banner`](../pkg/eddatui/banner.blood).
For example, this centres a 15-column heading with four blank columns on
each side.

```blood
let grid = terminal.new_grid(23, 5)
let area = terminal.rect(0, 0, 23, 5)
let theme = eddatui.Theme { accent: terminal.rgb(97, 163, 230) }
let options = eddatui.Banner { align: .Center }
eddatui.render_banner(mut grid, area, "EDDA", theme, options)
```

The default `Banner {}` starts at the top left and uses the theme accent
in bold. Choose `accent: false` for the ordinary foreground. Pass a
`ColourDepth` after the options to adapt either style. The default is
`.TrueColor`. Set `align` to `.Start`, `.Center` or `.End` for left, centre
or right alignment. With an odd number of spare columns, centring puts
the extra column on the right.

## Choosing a size

The original block alphabet covers ASCII A–Z, a–z, 0–9 and space. Both
letter cases share capital glyphs. A space occupies a full blank glyph.
For a nonempty heading of `n` supported characters, allow these dimensions.

| Size | Glyph | Gap between glyphs | Total columns | Rows |
| --- | --- | --- | --- | --- |
| `.Small` (default) | 3 × 5 | 1 | `4n - 1` | 5 |
| `.Large` | 6 × 10 | 2 | `8n - 2` | 10 |

If any character falls outside that alphabet or the selected size
cannot fit, the entire heading uses its original case on one line.
The renderer sanitizes terminal controls and converts tabs and line
feeds to spaces. It measures the result using the grid's width method.
A line wider than the available columns starts at the left and stops
before the first cluster that would overflow.

## Redrawing

The grid intersection determines the available space. Each call clears
that space to default blanks, including when the text is empty. A
zero-sized intersection leaves the grid untouched. Reuse the same area
to replace a heading with a shorter one. If the area itself shrinks,
the caller owns the vacated cells.

An active clip limits writes while preserving the heading position.
Existing wide glyphs that straddle the paint boundary remain intact.
The [cell tests](../pkg/eddatui/banner_tests.blood) exercise both sizes,
alignment, clipping and Unicode fallback with `blood test -k banner_cells`.
Actual block appearance depends on the terminal font.
