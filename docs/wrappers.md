# Wrap a widget

`Wrapper.draw` accepts a grid, a rectangle, mutable application state and
a paint callback. This example draws a disabled line with two columns of
left padding. The caller can count how often the body ran.

```blood
priv fn rule(mut count: u64, mut grid: terminal.Grid, move area: ui.tokens.Area) {
    count += 1
    terminal.hline(mut grid, area.x.to_u64(), area.y.to_u64(),
        area.w.to_u64(), .Single, terminal.default_style())
}

priv fn panel(mut grid: terminal.Grid) {
    let count = 0u64
    let wrapper = eddatui.Wrapper {
        enabled: false,
        padding: eddatui.Padding { left: 2, right: 1, top: 1 },
    }
    wrapper.draw(mut grid, terminal.rect(0, 0, 32, 3), mut count, rule)
}
```

Declare the `ui.tokens` dependency for the rectangle type as in the
[library manifest](../pkg/eddatui/package.blood). The default wrapper
is visible and enabled with zero padding.

1. Set `visible: false` to skip the callback and leave the grid unchanged.
2. Padding insets the requested rectangle before applying the grid clip.
   An empty or fully clipped rectangle skips painting. `padding.inner(area)`
   gives the same layout rectangle for input routing.
3. The callback runs once with that layout rectangle and the intersected
   clip. Use clip-aware terminal drawing operations and balance any nested
   clips. Leave resizing, resetting clips and committing the frame to the
   caller. Wide glyphs crossing the clip edge are preserved.
4. With `enabled: false`, every complete visible cell inside the padding
   gains the dim attribute, including unused blanks. Existing colours,
   attributes and glyphs remain. The margins keep their original contents.

You can call another wrapper inside a callback. The disabled appearance is
visual only. Use [form availability](forms.md#routing-input) or your own
input routing to prevent interaction.

Run `blood test -k widget_wrapper` for the [two paint callbacks and edge
cases](../pkg/eddatui/wrapper_tests.blood).
