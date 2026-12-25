# Compare bound dashboards

[The dashboard example](../examples/dashboard/main.blood) registers
[WarningList](../examples/dashboard/warnings.blood) in the application,
validates the graph and reuses the grid for successive data sets. The list
shows a severity marker, message and optional location. If it runs out of
rows, the last row reports how many warnings were hidden.

## Run the comparison

Follow the [workspace setup](../README.md#run-the-example). Set
`EDDACRAFT_TUI` to a clean checkout of
[eddacraft-tui 0.6.0](https://github.com/eddacraft/eddacraft-tui/tree/694ef32d9cdef586d4d8a3bcb242318320c90c07).
Use Python 3.11+, Rust 1.88+ and Cargo. From the repository root run

```sh
export BLOOD_NO_VERDICT_CACHE=1
blood check
blood test -k dashboard
python3 tests/dashboard.py
```

The [comparison](../tests/dashboard.py) generates a survey dashboard and
passes identical JSON to Blood and the [Rust reference](../tests/dashboard.rs).
The first state has two table rows and five warnings. The replay changes the
badge, metrics and table and clears the warnings. Provide metric values as
formatted strings. Numeric JSON values showed up as dashes in the Rust card.
The example reads up to 1 MiB from standard input and accepts 1–32 states at
dimensions up to 320 columns and 120 rows.

For a local check of the gate summary, set `ANVIL_TUI` to the consumer crate
and run `python3 tests/dashboard.py --consumer "$ANVIL_TUI"`. This also runs
the survey. It verifies two SHA-256 pins, reports the consumer revision and
compiles the external warning renderer in place through a Rust module path.
Only synthetic state is supplied. Keep local frames and consumer sources
out of logs and commits.

## Results

Each number counts differing glyphs at matching cell coordinates, including
spaces. The test checks the full array length and detects a single changed
blank. The glyph comparison excludes styles, cursor state and focus.

| Dashboard | Size | Cells | First draw | Replay |
| --- | --- | ---: | ---: | ---: |
| Survey | 160 × 64 | 10,240 | 484 | 461 |
| Survey | 40 × 16 | 640 | 210 | 185 |
| Gate summary | 160 × 64 | 10,240 | 814 | 791 |
| Gate summary | 40 × 16 | 640 | 116 | 103 |

At 160 × 64 both implementations show the headings, status label,
three metric labels and values, table headers, rows and all warning text.
Blood draws a compact metric line and a lowercase status tag. Rust draws a
bordered card and uses a different badge marker. Track positions also differ.

At 40 × 16 both surveys drop the fourth column, clip the long warning and
summarise the last two warnings. Both gate summaries omit the table data
rows and summarise all five warnings. Blood still shows the three compact
values and the full gate status label. The Rust layout clips those fields.
These observations cover the two inputs and sizes above.
