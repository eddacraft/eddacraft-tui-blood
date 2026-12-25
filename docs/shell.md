# Themed status screen

The [status example](../examples/status/main.blood) paints an 80 × 8 frame
without acquiring a terminal. After the [checkout setup](../README.md#run-the-example),
run these commands from the repository root.

```sh
blood check
blood run status.main
blood test -k shell_theme
```

The example prints the text of each captured row, including the three badges
`[ BLOCKED ] Blocked`, `[ ?? ] Unknown` and `[ ERR ] Failed`. Inspect
[frame cells](frames.md) to compare styles. The blocked badge uses bold text
on an error fill. In monochrome, the fill becomes reverse video. Unknown
uses muted text, and Failed uses bold error text. See the
[eight badge meanings and role styles](theme.md) for the full set.
To supply a custom label, pass it as the final argument to
`status_badge`.

## Compose a screen

Add the same `terminal` dependency as the [library](../pkg/eddatui/package.blood)
when painting your own grid. A theme override changes only the specified roles.

```blood
let grid = terminal.new_grid(80, 24)
let theme = eddatui.Theme { accent: terminal.rgb(97, 163, 230) }
let area = eddatui.render_shell(mut grid, "Review", "q quit", theme, .Plain, .Ansi256)
eddatui.status_badge(mut grid, area, 0, .Unknown, theme, .Ansi256)
let frame = eddatui.capture(grid, "")
```

Start each draw on a cleared grid. `render_shell` reserves one header row
and one footer row, with the header taking priority on a single row.
A zero dimension leaves no content. Draw in the full-width rows starting
at `area.top` for `area.rows` rows. Badge positions are relative to that area.
Title and hint text pass through the terminal package's sanitiser.
Hints yield to the right-aligned wordmark with two columns of separation.
The default theme shows the eddacraft wordmark. `.Branded` adds the
square mark to the header and spaces out the footer name. `.Plain` omits
the header mark and uses a compact footer name. Use `.Unbranded` to
show just the title and hints. The `unbranded_theme()` preset also hides
both wordmarks with any chrome choice.

## Resolve colour depth

Pass output facts to `eddatui.colour_depth(is_tty, no_color, colorterm, term)`.
Each optional value distinguishes `.None` from `.Some("")`. The first applicable
rule wins.

1. Redirected output, any present `NO_COLOR`, `TERM=dumb` or an explicitly
   empty `TERM` selects `.Mono`.
2. `COLORTERM` equal to `truecolor` or `24bit` ignoring ASCII case selects
   `.TrueColor`, even with no `TERM`.
3. A `TERM` containing `256color` selects `.Ansi256`.
4. Any remaining named terminal selects `.Ansi16`. Missing `TERM` selects
   `.Mono`.

## Palette

The [19 reference entries](../pkg/eddatui/theme.blood) follow the
[0.6.0 palette](https://github.com/eddacraft/eddacraft-tui/blob/694ef32d9cdef586d4d8a3bcb242318320c90c07/src/theme/depth.rs).
The table lists the original eight colours in the default theme.

| Role | RGB | xterm index | ANSI slot |
| --- | --- | --- | --- |
| `fg` | #EBEBEB | 255 | Bright white |
| `bg` | #0D0D0F | 232 | Default |
| `accent` | #D95A00 | 166 | Yellow |
| `muted` | #85858A | 102 | Bright black |
| `error` | #CF5E5E | 167 | Red |
| `success` | #3B9762 | 65 | Green |
| `warning` | #D08C38 | 172 | Yellow |
| `info` | #61A3E6 | 75 | Blue |

`adapt_colour` keeps truecolour values. For custom RGB values outside
the reference palette it chooses the nearest xterm cube or greyscale
entry at 256 colours, or the nearest reference entry excluding Ember at 16.
`adapt_style` makes exact Ember foregrounds bold at 16 colours and below.
Monochrome clears both colours and reverses filled backgrounds that would
retain a colour at 16.
