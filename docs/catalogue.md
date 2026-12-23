# Render a dashboard with the built-in components

Use `eddatui.spec_registry<S>()` to [validate and draw](components.md)
a [parsed dashboard](spec.md). The registry includes all 12 names in
`eddatui.base_catalogue()`, three charts and one reserved placeholder.
The base set alone matches the [public name fixture](../tests/fixtures/json_render/catalog-names.json).
Use `registry.validate(spec)` for a graph that includes charts or
application components.

Clear the grid before each frame. Pass the same graph and fresh data to
`registry.render` after a resize. Every built-in receives the same
[bounded, sanitised props](binding.md) as an application component.
A missing, null or structured display value generally appears as `—`.
Empty areas skip the element and its children.

## Fit the dashboard to a pane

The width of the assigned rectangle determines the layout. For example,
a 99-cell grid inside a 160-cell terminal still collapses to one column.
Call `eddatui.spec_breakpoint(width)` to use the same rule in your own
component.

| Local width in cells | `SpecBreakpoint` | Grid columns |
| --- | --- | --- |
| 0–99 | `Narrow` | One |
| 100–159 | `Medium` | Requested count, limited by width and child count |
| 160 and above | `Wide` | Same as medium |

Only these three containers lay out child IDs. Each assigns up to 512
children in order. Earlier tracks receive any spare cells from division.

- **Stack** divides the height evenly. Set `direction` to `horizontal`
  to divide the width instead.
- **Grid** fills rows from left to right. The final row divides its
  width among the remaining children. `columns` defaults to two for
  absent or invalid input. Zero requests one.
- **Card** draws a rounded border with an optional `title` and divides
  the interior vertically. A two-row card has no space for children.

Stack and Grid accept `gap` in cells. Use `md` for one, `lg` or `xl` for
two, or a nonnegative integer capped at four. Other values give zero.
Gaps shrink before children disappear. A vertical Stack of three or
more children reserves up to four rows per child before adding gaps.

At 80 × 24, the [public templates](../tests/fixtures/json_render/)
show the last metric and first table reading. The watch template also
shows progress and the running check. Additional rows and nested content
can still be clipped. For more detail, allocate a taller area or let
the application scroll a larger grid. The renderer has no scroll state.

## Choose a display component

| Type | Props and visible result |
| --- | --- |
| `Separator` | A horizontal rule on the first row. |
| `Heading` | One line of `children`. A nonnegative integer `level` above one uses normal text. The default is a bold accent title. |
| `Text` | Wraps `children` at word and grapheme boundaries. Use `variant: "muted"` for secondary text. |
| `Badge` | A padded `children` label, falling back to `label` when omitted. The variants `destructive`, `success` and `warning` convey severity. Other variants use muted text. |
| `StatusBadge` | Prints `[status] label`. Recognises `pass`, `ok` and `success`, `fail` and `error`, `warn` and `warning`. Skipped and unknown states use muted text. Other values use the info colour. |
| `Alert` | An optional `title` in a rounded border. Wraps the first present body field among `children`, `description` and `message`. The border uses `type`, then `variant`, defaulting to `info`. Recognises warning, error and success states. |
| `Progress` | Clamps numeric `value` between zero and `max`. Invalid values become zero. A missing, invalid or nonpositive maximum becomes 100. A second row shows the string `label` or rounded percentage. |
| `MetricCard` | A compact `label` and `value` on one line. A `trend` of `up`, `down` or `flat` adds ▲, ▼ or ▬. |
| `Table` | Header array `columns` and a `rows` array of cell arrays. Missing or empty columns produce no output. Missing rows leave the header. Short or malformed rows show dashes for missing cells. |

`eddatui.spec_table_columns(width, total)` keeps one leading column per
12 cells, up to the schema size. A nonempty schema keeps at least one.
Widths 1–23 therefore show only the first column, and 24 can show two.
Each non-final column leaves its last cell free to separate adjacent
values. Text clips to whole graphemes and extra rows are omitted.

## Plot a series

Pass an array of numbers in `data`, either directly or through a
binding. This element reads the `rain` array from the draw data.

```json
{"type":"LineChart","props":{"title":"Rain","data":{"$data":"rain"}}}
```

Charts examine the first 1,000 entries and skip invalid samples. An
empty series leaves the area untouched. Bars and sparklines use a zero
baseline, treat negative values as zero and scale against the full
prepared series. Positive flat samples fill the available height.

| Type | Rendering |
| --- | --- |
| `LineChart` | Joins signed samples scaled between the minimum and maximum. A flat series sits in the middle. A string `title` uses the first row if space permits. When samples outnumber columns, the plot samples across the series. One column shows the first point. |
| `BarChart` | Three cells per bar with one cell between bars. Also accepts objects such as `{"label":"Tue","value":4}`. Labels use the bottom row when space permits. |
| `SparklineChart` | One column per sample, using eighth-cell blocks. Like bars, trailing samples outside the area are omitted. |

**HeatMap is a placeholder.** Its registered renderer displays
`[HeatMap: placeholder]`. An unregistered type fails validation and
displays `[Type: not available in terminal]` if drawn anyway.

After [workspace setup](../README.md#run-the-example), run
`blood test -k catalogue_frames` to check styled cells on the headless
grid, including repeated 96-row renders at 99, 100, 159 and 160 columns.
