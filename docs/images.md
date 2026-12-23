# Images in a terminal grid

Use `render_image` to draw a small RGB image with ordinary terminal cells.
This is the only image route in the Blood library. The independent
[Linux display results](image-probe.md) describe what happened when a probe
sent graphics bytes directly to a terminal.

## Draw a checkerboard

```blood
let grid = terminal.new_grid(10, 6)
let pane = terminal.rect(1, 1, 8, 4)
let pixels = eddatui.checkerboard(8, 7)
let route = eddatui.render_image(mut grid, pane, 8, 7, pixels, .NoReply, .TrueColor)
```

The white top-left pixel uses the foreground of `▀` at column 1, row 1.
The black pixel below uses its background. The next cell reverses the
colours. Each pair of pixel rows occupies one cell row, so the seventh
pixel row has the default background. The renderer crops at the right and
bottom edges and respects the grid clip without moving the source origin.
Redrawing a smaller image clears unused cells in the same pane. Wide glyphs
crossing the boundary stay intact. If the pane moves, repaint its old area
as part of the surrounding screen.

Supply a row-major slice of `terminal.Color` values, one per pixel.
Both dimensions must be between 1 and 256 inclusive, with at most 16,384
pixels in total. The generator checks these limits before allocating and
returns an empty vector for invalid sizes. The renderer returns `.Invalid`
without touching the grid for invalid sizes or a short buffer. It ignores
trailing pixels. Neither function reads files or decodes compressed images.

The caller supplies the destination and [colour depth](shell.md).

- Use `.Redirected` for a pipe. This and `.Mono` select `.Text`, a clipped
  `[image]` marker. Use `eddatui.capture(grid, "").row(1)` to obtain the
  plain row for the example above.
- With colour, `.NoReply`, `.Disabled` (graphics switched off),
  `.Unavailable`, `.UnknownMux` and `.Unverified` all select `.HalfBlocks`.
  These inputs record why an application needs the fallback. The function
  never probes the terminal, waits for input or sends a graphics command.

Run `blood test -k image_fallback` to check the cells, resize behaviour and
captured encoder output. The tests use synthetic inputs.

## Outbound graphics assessment

Blood 0.0.19 pins [terminal, tui and ansi](../package.lock) at
`2d107f137191b2c89b36998034017627a48fbf34`. Inspection found **no
outbound image transport** for any of the three protocols. The
[capabilities and probe](https://github.com/anomalyco/blood/blob/2d107f137191b2c89b36998034017627a48fbf34/pkg/terminal/color_caps.blood#L153-L202)
carry terminal identity, colour and multiplexer facts. The
[grid encoder](https://github.com/anomalyco/blood/blob/2d107f137191b2c89b36998034017627a48fbf34/pkg/terminal/encode.blood#L1082)
tracks cells. It has no external image plane to invalidate when a cell
changes. The [Rust ImagePane](https://github.com/eddacraft/eddacraft-tui/blob/694ef32d9cdef586d4d8a3bcb242318320c90c07/src/widgets/image_pane.rs#L1-L12)
delegates protocol selection to a separate Rust dependency.

| Protocol | Detection in the pinned toolkit | Direct placement and removal | Cover, repaint and resize |
| --- | --- | --- | --- |
| Kitty graphics | [APC replies](https://github.com/anomalyco/blood/blob/2d107f137191b2c89b36998034017627a48fbf34/pkg/terminal/input/replies.blood#L58-L72) get generic framing. [Kitty flags](https://github.com/anomalyco/blood/blob/2d107f137191b2c89b36998034017627a48fbf34/pkg/terminal/input.blood#L187-L204) negotiate the keyboard. Neither confirms a graphics query ID. | No APC image upload, placement IDs or targeted deletion. | No placement tracking to remove covered pixels, restore exposed content or replace a resized placement. |
| Sixel | [DA1 decoding](https://github.com/anomalyco/blood/blob/2d107f137191b2c89b36998034017627a48fbf34/pkg/terminal/input/escape.blood#L338-L342) produces a payload-free `DeviceAttrs`. The Sixel attribute cannot be read from that event. | No raster encoder, cursor-anchored DCS drawing or image cleanup. | The cell diff cannot track the raster footprint, erase it on cover or resize, or retransmit it on repaint. |
| iTerm2 inline images | [OSC parsing](https://github.com/anomalyco/blood/blob/2d107f137191b2c89b36998034017627a48fbf34/pkg/terminal/input/replies.blood#L49-L58) handles colour reports. An iTerm2 version identifies a terminal without verifying inline image support. | No OSC 1337 inline file sender, sizing or removal operation. | No record of the occupied rows for clearing, covering, resending or reflowing an inline image. |

For each protocol the same gaps apply through a multiplexer.
[Generic passthrough](https://github.com/anomalyco/blood/blob/2d107f137191b2c89b36998034017627a48fbf34/pkg/terminal/encode.blood#L245-L285)
wraps bytes for tmux, chunks them for GNU screen and passes them unchanged
for Zellij or direct output. It cannot confirm forwarding, associate a reply
with the outer terminal or clean up a placement on exit. All three transports
are unsupported in the library. Their end-to-end Blood behaviour remains
untested, as do terminal and multiplexer combinations outside the display
report.

For a future transport, consider direct Kitty graphics only, with explicit
opt-in, no multiplexer and an affirmative reply for the exact query ID.
Keep the size limits above and require display, cover, repaint, resize,
removal and exit checks through the integrated Blood route before enabling
it. Keep the fallback for every other case.
