# Image display on Linux

We selected the [Kitty graphics protocol](https://sw.kovidgoyal.net/kitty/graphics-protocol/)
for an opt-in experiment with a direct connection. Its query returns an ID
and its delete operation can target the same image across repaints. Keep
the [cell fallback](images.md) for other paths. These are observations of
independent Python wire probes, before any Blood graphics integration.

## What appeared

WezTerm 20261213-151505-e404ea20 ran with software rendering on a
private Xvfb display on Ubuntu 25.10 x86-64. Each of six runs used a
fresh emulator and, where indicated, tmux 3.5a with an empty configuration
and a separate server. No passthrough settings. Each direct run started at
80×24 cells of 10×22 pixels, with zero padding and no tab bar. tmux
reserved one status row. The application used the alternate screen.

The counts are red or green image pixels in the window after each
operation. A full image contains 1,760. At each full placement all 16
square centres matched the red and green pattern. Each run started
with zero such pixels, and each child exited normally.

| Protocol | Path | Place | Cover | Repaint | Resize | Move | Remove | Exit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Kitty | direct | 1760 | 0 | 1760 | 1760 | 1760 | 0 | 0 |
| Kitty | tmux | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Sixel | direct | 1760 | 0 | 1760 | 1760 | 1760 | 0 | 0 |
| Sixel | tmux | 1760 | 0 | 1760 | 0 | 1760 | 0 | 0 |
| iTerm2 | direct | 1760 | 0 | 1760 | 1760 | 1760 | 0 | 0 |
| iTerm2 | tmux | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Sixel disappeared on the tmux resize until the explicit redraw. Through
tmux, Kitty and iTerm2 got no query reply and no visible image. We sent
the payloads regardless of reply **only in the isolated experiment**.
The protocol names label encodings. We did not run the Kitty or iTerm2
applications. Other terminal builds, passthrough and other systems are
untested.

## Reproduce the observation

Use a disposable emulator session. Capture the window before drawing
and after each step. Use one-based row and column in cursor commands.
In raw mode allow 650 ms for a query response. No query changes the
caller's terminal selection automatically.

- Kitty. Send APC `Gi=31,s=1,v=1,a=q,t=d,f=24;AAAA` with an ST
  terminator. We received APC `Gi=31;OK` ST directly. Place with APC
  `Ga=T,f=100,i=8,c=4,r=2,q=2;` followed by the base64 PNG and ST.
  Before erasing, send APC `Ga=d,d=I,i=8,q=2;` ST.
- [Sixel](https://wezterm.org/escape-sequences.html). Send primary
  device attributes CSI `c`. The direct reply was CSI
  `?65;4;6;18;22;52c` and tmux returned CSI `?1;2;4c`. Both include
  4. Encode the two colours in DCS `0;1;0q` with square pixels,
  a 40×44 raster and one pass per colour per six-row band. End with ST.
- [iTerm2](https://iterm2.com/documentation-images.html). Send OSC
  `1337;ReportCellSize` BEL. We received OSC
  `1337;ReportCellSize=16.5;7.5;1.3` ST directly. This gives metrics,
  not image confirmation. Send OSC
  `1337;File=inline=1;width=4;height=2;preserveAspectRatio=0:`, the
  base64 PNG and BEL.

1. Generate 40×44 RGB pixels in alternating 10×11 squares, red first.
   Use pure red and green. Position at row 3 column 5. Expect pixels
   x=40…79, y=44…87, inclusive.
2. Clear both rows with four spaces each, then print four Xs on each
   row. Expect no remaining colour. Repaint the original image.
3. Resize the window from 800×528 to 960×704. Observe before repaint.
   Clear the old location and place at row 6 column 9. Expect only
   x=80…119, y=110…153.
4. Clear the new location and return to the primary screen. Observe
   both states. Allow 900 ms after startup and resize and 450 ms for
   each other transition. Count pixels with an absolute red and green
   channel difference above 150, then sample the square centres.

This checks a single image at fixed positions. Partial overlays, sink
failures, limits and cleanup by a Blood application require separate
transport tests. Sixel and iTerm2 lack the tested ID-specific removal
path used to select Kitty here.
