# Blood graphics on direct WezTerm

Use [the opt-in transport](transport.md) only after a matching reply
on a direct connection. This check used WezTerm 20261213-151505-e404ea20
on Ubuntu 25.10 x86-64, with Blood 0.0.19 and Clang 20.1.8. The emulator
ran on an isolated Xvfb display using software rendering. The test did
not use a multiplexer, a physical display or the Kitty application.

Unlike the [initial protocol comparison](image-probe.md), the
[Blood example](../examples/image_probe/main.blood) constructs the
query, handles the reply and uses the library for placement, cleanup
and recovery. A separate process controls a fresh terminal and forwards
the bytes. The probe uses a fixed layout and synthetic pixels.

## Visible results

With no padding, tab bar or status line the initial window was 800×528
pixels, or 80×24 cells. WezTerm returned APC `Gi=31;OK` ST in each
session that sent a complete query. One answer sufficed across frames.

| Step | Visible image pixels | Inclusive pixel range |
| --- | ---: | --- |
| Before placement | 0 | None |
| Place at row 3, column 5 | 1,760 | x 40–79, y 44–87 |
| Cover with two rows of Xs | 0 | None |
| Uncover and repaint | 1,760 | x 40–79, y 44–87 |
| Resize to 96×32 before redrawing | 1,760 | x 40–79, y 44–87 |
| Move to row 6, column 9 | 1,760 | x 80–119, y 110–153 |
| Remove | 0 | None |
| Return to the primary screen | 0 | None |

Rows and columns start at one. Pixel coordinates start at zero.
All 16 square centres alternated red and green at each visible step.
The old location was empty after the move.

Two additional sessions deliberately stopped a query after 12 bytes
and a replacement after 128 bytes, respectively. After each failure,
the library selected cells and supplied recovery bytes. The example
painted a distinctive text label between two vertical bars on each
row, followed by `next` on the row below. The entire window matched a
fourth, clean text-only session pixel for pixel. No checkerboard pixels
remained. All four runs restored terminal modes and input descriptor
flags. This exercises a recovering channel. A permanently disconnected
display cannot confirm cleanup.

## Reproduce the check

Use Linux with WezTerm, a monospace font giving 10×22 cells at 12 pt,
Xvfb, xauth, xdotool, Python 3.11+ and Pillow with X11 support.
Complete the [workspace setup](../README.md#run-the-example), then run

```sh
blood check
blood test -k image_transport
blood --frozen build image_probe.main -o .blood/image_probe
python3 tests/observe_images.py .blood/image_probe
```

The observer creates a new virtual display and temporary home. It uses
a fresh window for each case and compares captured pixels. A different
font or scaling may change the geometry and invalidate the comparison.
The check is optional and separate from headless CI.

The fixture reads one bounded reply through a pipe in `direct` and
`placement-failure` mode. The observer forwards each LF-delimited
output record without its final LF. The other modes are `reference`
and `query-failure`. Leave `EDDATUI_IMAGE_PROBE` unset outside this
fixture. Never pipe the test output directly to an interactive terminal.
