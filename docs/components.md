# Add an application component

The [weather dashboard](../examples/weather/main.blood) draws one JSON
graph twice, with synthetic morning and evening readings. After
[workspace setup](../README.md#run-the-example), run these commands from
the repository root.

```sh
blood check
blood --frozen build weather.main -o .blood/weather
.blood/weather
blood test -k custom_component
```

The first screen shows clear conditions, 19 °C, wind speeds of 12 and
18 km/h and two advisories. The evening screen shows a storm, 15 °C,
wind speeds of 45 and 53 km/h, strong gusts and heavy rain. The program
prints the text rows of the headless grid. The tests also compare styles.

## Register and validate

Choose an application state type that implements `std.Storable`. Both
callbacks share that state. Build the registry once, check registration
and validate the graph before the first draw.

```blood
let registry = eddatui.spec_registry<Weather>()
if !registry.register("Advisories", advisory_list()) {
    fail eddatui.SpecError { message: "Advisories name already in use" }
}
let spec = dashboard()?
if !registry.validate(spec).is_empty() {
    fail eddatui.SpecError { message: "Invalid weather dashboard" }
}
```

The [registry](../pkg/eddatui/spec_registry.blood) matches type names
exactly, including case. Registration returns `false` for any name in
the [base catalogue](../pkg/eddatui/spec_validate.blood) or already
registered by the application. The original renderer stays in place.
This deliberately differs from the [Rust registry at 694ef32](https://github.com/eddacraft/eddacraft-tui/blob/694ef32d9cdef586d4d8a3bcb242318320c90c07/src/json_render/registry.rs),
which replaces the earlier renderer.

`registry.validate(spec)` checks the graph against the base names and
successful registrations. Validation recognises all base names. This
example uses the initial built-in renderers for `StatusBadge`,
`MetricCard` and `Table`. The tests also use `Text`. When drawing without
validation, an unknown type produces a sanitised, clipped
`[Type: not available in terminal]` marker and the walker skips its
children. A recognised name without an installed renderer has the same
fallback.

## Draw and lay out the children

```blood
terminal.clear(mut grid)
let area = eddatui.SpecArea { width: grid.cols, height: grid.rows }
let state = Weather {}
let visits = registry.render(spec, data, mut state, mut grid, area)
```

Each draw binds every element against one read-only JSON value. The
[application renderer](../examples/weather/advisories.blood) receives
the prepared `items` array through `{"$data":"alerts"}`. Its paint
callback writes one clipped line per advisory. An empty array displays
`No advisories`. A missing or malformed list or an entry without a
string message displays `! —`. Its layout callback reserves those same
rows, then assigns the children in order. Each gets one row until the
last child, which takes the remaining space for the station table.
Children with no room are omitted.

The [binding and rendering contract](binding.md) covers callback
signatures, sanitisation, clipping and visit limits. Application paint
code must stay inside its assigned rectangle. The lower-level
`eddatui.render_spec` entry point still uses only the supplied map.
