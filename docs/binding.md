# Bind a dashboard to live data

Reuse a [parsed specification](spec.md) across draws. Pass one
`std.json.Value` as the data context each time. The renderer prepares the
props for each visited element using its available space. Both the
specification and the data remain unchanged.

## Resolve a prop

For example, the following props read the name of the first check.

```json
{"label":{"$data":"checks.0.name"}}
```

With `{"checks":[{"name":"Build"}]}` as data, the component receives
`{"label":"Build"}`. You can inspect this step independently with
[`eddatui.bind_props(props, data, area)`](../pkg/eddatui/spec_bind.blood).

- The outer props object is a bag of named values. Within those values,
  only an object containing exactly one string-valued `$data` member
  binds. Nested objects and arrays can contain references. Objects with
  siblings or a non-string `$data` retain their fields.
- Dots separate object keys and zero-based decimal array indexes.
  Empty segments are ignored. An empty path selects the entire context.
  Data supplied by the application stays literal, including `$data` objects.
- Missing, invalid or out-of-range lookups produce JSON null.
  `eddatui.display_value(value)` formats a prepared scalar as text and
  shows an em dash (`—`) for null or structured values.

## Draw into a grid

Call [`eddatui.render_spec`](../pkg/eddatui/spec_walk.blood) with a
`Map<str, eddatui.SpecComponent<S>>` keyed by exact component names and
a mutable application state of type `S: std.Storable`. Use absolute cell
coordinates for `SpecArea`. To redraw a whole screen, clear the grid first.

```blood
terminal.clear(mut grid)
let area = eddatui.SpecArea { width: grid.cols, height: grid.rows }
let visits = eddatui.render_spec(spec, data, components, mut state, mut grid, area)
```

Each component supplies two named functions. The
[recording component](../pkg/eddatui/spec_walk_tests.blood) demonstrates
the signatures.

1. `paint(mut state, props, area, mut grid)` draws the element itself.
   Restrict writes to the supplied rectangle. The callback has access to
   the whole grid. Handle absent or ill-typed fields locally.
2. `layout(mut state, props, area, count)` receives the same prepared
   props. Return a `Vec<eddatui.SpecArea>` in child order. Return fewer
   rectangles to omit trailing children, or an empty vector for a leaf.
   The renderer clips each rectangle to the parent and ignores extras.

## Limits and fallback output

Each array or object contributes at most its first 1,000 entries.
Each string and key uses the first `max(1024, 4 × width × height)` Unicode
scalars. Terminal controls, line and paragraph separators, bidi controls
and selected zero-width formatting characters count against the limit
and are removed. When keys then coincide, the first stored value wins.
A path longer than the limit resolves to null to avoid selecting a
different key by truncation. These bounds apply to prepared display
values. The JSON parser and lookup in the original data run separately.

The root is clipped to the grid. Empty rectangles cost zero visits.
A repeated child draws once per assigned rectangle. The layout count
is capped at the remaining visit budget. Every draw starts with 4,096
visits, shared across all branches. Validation is optional for drawing.

| Condition | Visible result |
| --- | --- |
| Missing element | `[missing: id]` |
| No renderer for a type | `[Type: not available in terminal]` |
| Non-object props on a manually built element | `[invalid props]` |
| Depth 64, counting the root as zero | `[max render depth reached]` |
| Visit 4,096 | `[render budget reached]`, then the walk stops |

A marker replaces the element and skips its children. Marker names
are cleaned and the line is clipped to the area. The visit count includes
markers. As in the pinned Rust renderer, `visible` is stored but unevaluated.

Run `blood test -k spec_bounds` after [workspace setup](../README.md#run-the-example)
to check binding, both callbacks and the walk limits.
