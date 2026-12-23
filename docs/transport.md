# One optional image on direct WezTerm

Use `eddatui.image_session` for one RGB image on a full-screen Linux
terminal. The [Linux display results](image-display.md) cover one direct
WezTerm build. Other emulator builds, remote connections and multiplexers
have no display guarantee. Leave graphics disabled on unverified paths.
The [ordinary cell renderer](images.md) works independently.

The application owns terminal configuration, a serial byte sink, raw
input, the clock and cleanup. Reserve query ID 31, image ID 8 and the DEC
saved cursor slot for this session. Keep the image session on the same
stream as your cell frames. Start a fresh one for each terminal session.

## Negotiate once

The following synthetic transcript uses an in-memory sink that accepts
each complete write. Both reads include ordinary typing.

```blood
let opts = eddatui.ImageOptions { enabled: true, tty: true, kind: .WezTerm, mux: .None }
let images = eddatui.image_session(opts, 100)
let keys = std.bytes.Bytes.new()
let sink = images.query()
assert !sink.is_empty() && images.delivered(true)
assert !images.receive(12, b"x\x1b_Gi=31;", mut keys)
assert images.receive(13, b"OK\x1b\\y", mut keys)
assert keys.to_str()? == "xy"

let grid = terminal.new_grid(80, 24)
let pane = terminal.rect(4, 2, 4, 2)
let pixels = eddatui.checkerboard(40, 44)
let frame = images.frame(mut grid, pane, 40, 44, pixels, [])
assert frame.route == .Graphics
sink.push(frame.wire)
assert images.delivered(true)
let removal = images.close(mut keys)
sink.push(removal.wire)
assert images.delivered(true)
```

In production, set `tty` from the output descriptor and supply the
observed `kind`, `mux`, `remote` and `depth` values. Set `enabled` only
with user opt-in. It defaults to false. `query()` returns bytes once,
only on Linux for an interactive local WezTerm with `mux: .None` and
colour enabled. It returns an empty string otherwise.

For **every nonempty** query, frame or close write, call
`images.delivered(accepted)` exactly once. Only report true if the whole
string was accepted. Never interleave writes. A pending write blocks
further frames and cleanup until acknowledged.

Pass raw input through `receive` before key decoding. Supply the current
time and the absolute deadline in the same monotonic units. On timeout
call `images.receive(deadline, b"", mut keys)`. Feed the returned bytes
in `keys` to the ordinary decoder after every read and after close.
Only a complete matching positive reply before the deadline enables
graphics. A negative or malformed answer addressed to this query ends
negotiation. Other input passes through, apart from a possible reply
prefix held until resolved. A matching byte sequence typed or pasted by
a user is indistinguishable from the reply.

## Paint and remove

1. Repaint the underlying grid, including the old pane if it moved.
   Call `frame` with the current clip active. The pane uses zero-based
   cell coordinates. Pass the rectangles of **all** overlays above the
   image in the last argument. Paint those overlays after `frame`.
2. Check the route and write any `wire` before flushing cell changes.
   Acknowledge it before proceeding. Call `terminal.encoder_forget` on
   the cell encoder after external writes so it recomputes the cursor
   and pen. Skip acknowledgement when `wire` is empty.
3. Before leaving the screen, call `close(mut keys)` and deliver any
   remaining bytes. Repeated successful closes are silent.

| Route | Result |
| --- | --- |
| `.Graphics` | The image occupies the whole pane above the underlying grid. An unchanged placement sends nothing. Pixel, pane or screen-size changes delete the old ID before uploading. |
| `.Cells` | On a draw the renderer fills the clipped pane with half blocks or a plain marker for monochrome and redirected output. Even a partial clip or one intersecting overlay retires the whole graphics placement. Uncovering allows a fresh upload. |
| `.Invalid` | Invalid dimensions or a short buffer leave cells untouched. Deliver any deletion for an old placement. |
| `.Pending` | An earlier write still needs its delivery result. Do not advance the frame. |

Both sides must be 1–256 pixels with at most 16,384 pixels in total.
Supply row-major `terminal.rgb` colours. Non-RGB colours use cells.
The [Kitty graphics protocol](https://sw.kovidgoyal.net/kitty/graphics-protocol/)
upload uses direct 24-bit RGB in Base64 chunks up to 4,096 bytes. It
saves the cursor, moves to the absolute pane origin and restores the
cursor after the last chunk. The quiet upload has no display
acknowledgement. A successful write alone cannot establish visibility.

## Interrupted writes

Report false on short, rejected or uncertain delivery. Stop sending
bytes. On the same channel, request the frame again or call `close` to
abandon it. Deliver that recovery string **before** any ordinary output.
It starts with CAN and ST to cancel a partial command. After a possible
placement or deletion it also removes image 8 and moves the cursor home.
Retry failed cleanup through the same API. Once recovered, refresh the
cell encoder and flush the fallback grid. Graphics stay disabled until
a new session.

A permanently unavailable sink cannot guarantee cleanup or a visible
fallback. Surface the write failure and restore terminal modes through
the application's normal exit path. Never redirect pending escape bytes
to another descriptor.

Run `BLOOD_NO_VERDICT_CACHE=1 blood test -k image_transport` for
synthetic transcripts and interrupted writes. The
[Blood observation fixture](../examples/image_probe/main.blood) uses
pipes and LF-separated frames for a dedicated private observer. Its
`EDDATUI_IMAGE_PROBE` modes are `direct`, `reference`, `query-failure`
and `placement-failure`. Leave this variable unset outside the observer.
