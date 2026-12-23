# Comparing headless frames

Use [`eddatui.capture(grid, focus)`](../pkg/eddatui/frame.blood) after painting
a Blood `terminal.Grid`, before the host presents it. The result owns the
pending cells in row-major order. At zero-based coordinates `(x, y)`, inspect
`frame.cells[y * frame.cols + x]`. A wide glyph occupies a leading cell of
width two and a continuation of width zero with empty text. A blank has
width one and retains its style.

For a timed test, pass `eddatui.replay` the column and row counts, the initial
application state, a sequence of `FrameStep<E>` values and two functions.
Each step carries an application event and an absolute time in nanoseconds.
Steps run in the supplied order.

1. The update function consumes the state, reads the event and time, and
   returns the next state.
2. The paint function reads that state and time, draws into a cleared grid
   with the cursor initially hidden at the origin, and returns a focus ID.
   Use an empty string when nothing has focus.

The returned vector holds one frame per step. Equality compares dimensions,
every grapheme, width, foreground, background and attribute, the focus ID,
and cursor position and visibility. Keep traces small enough to hold all
frames in memory. The [tests](../pkg/eddatui/frame_tests.blood) include a
Tab event and a timed cursor blink. No host input or wall clock is involved.

## Reference frames

The test fixtures `selected_ansi16` and `selected_mono` are 12 × 1 crops of
the [Rust theme samples](https://github.com/eddacraft/eddacraft-tui/tree/694ef32d9cdef586d4d8a3bcb242318320c90c07/src/theme/snapshots).
Both start at column 0, row 1 of the source buffer. Each contains
`selected row` with one column per ASCII character, including the space.
The crops cover cells only. Cursor and focus come from the synthetic tests.

| Rust snapshot suffix | Foreground | Background | Modifiers |
| --- | --- | --- | --- |
| `at_16_colours` | Default | Yellow (ANSI 3) | Bold |
| `without_colour` | Default | Default | Bold and reversed |

To regenerate the two cell runs from an adjacent public Rust checkout,
run this from the Blood repository root.

```sh
rev=694ef32d9cdef586d4d8a3bcb242318320c90c07
prefix=src/theme/snapshots/eddacraft_tui__theme__depth__tests__snapshot_frame
for sample in at_16_colours without_colour; do
  git -C ../eddacraft-tui show "$rev:${prefix}_$sample.snap" |
    sed -n '6p' | grep -oE '.\[[^]]*\]' | head -12
done
```

Line six follows four lines of snapshot metadata and the first buffer row.
Transcribe each character and its bracketed attributes into the corresponding
fixture in `frame_tests.blood`. The fixtures expand a uniform style across
the twelve characters. Run `blood test -k frame_harness` after the
[checkout setup](../README.md#run-the-example) to compare both captures.
