# Declarative JSON rendering

| ID | Priority | Status |
| --- | --- | --- |
| SPEC | high | Complete |

**Last reviewed:** 2026-12-23

## Purpose

Let an application supply a flat JSON component graph, bind data and add its own renderers without editing the library.

## In Scope

The public [JSON fixtures](https://github.com/eddacraft/eddacraft-tui/tree/694ef32d9cdef586d4d8a3bcb242318320c90c07/tests/fixtures/json_render), catalogue, renderer, extension API and synthetic bound data.

## Work Items

### SPEC-001: Parse and validate the public format

- **Intent:** Distinguish an invalid document from a valid spec with missing display data.
- **Expected Outcome:** Round-trip root, elements, heterogeneous props and ordered child IDs. Validate component names, missing roots, dangling children, cycles and layout fan-out. Specify duplicate-key handling and allow shared children.
- **Validation:** `blood test -k spec_parse` round-trips all three public dashboard templates, checks the catalogue name fixture and asserts useful diagnostics for each invalid case.
- **Dependencies:** BASE-001
- Verification mapping: plans/verification/SPEC-001.md
- **Files:** `pkg/eddatui/spec*.blood`, `pkg/eddatui/package.blood`, `tests/fixtures/json_render/`, `docs/spec.md`
- **Evidence:** Ten Linux x86-64 parser and validation tests passed without skips, including all three pinned templates and an acyclic chain of 50,000 elements. Binding and rendering remain open.
- **Integration:** [PR #5](https://github.com/eddacraft/eddacraft-tui-blood/pull/5) at `7107d91`.
- **Status:** Complete

### SPEC-002: Bind data and bound the render walk

- **Intent:** Apply the same display rules to literal props and data supplied at runtime.
- **Expected Outcome:** Resolve nested `$data` references with a defined missing-value fallback. Before layout or painting, sanitise nested strings and keys, limit per-area text and cap collections at 1,000 entries. Bound depth at 64 and visits at 4,096 even for shared subtrees. Degrade predictably on invalid props or exhausted budgets.
- **Validation:** `blood test -k spec_bounds` checks missing, null and wrong-type data, terminal control sequences, oversized collections, cycles and repeated children. Assert bounded visits and control-free display values at the component boundary.
- **Dependencies:** SPEC-001
- Verification mapping: plans/verification/SPEC-002.md
- **Files:** `pkg/eddatui/spec_bind*.blood`, `pkg/eddatui/spec_walk*.blood`, `docs/binding.md`
- **Evidence:** Ten tests cover both callback boundaries, long paths, sanitised collisions, depth and visit limits. A shared graph stops at 4,096 visits including a single final marker. The application owns paint within the assigned area.
- **Integration:** [PR #7](https://github.com/eddacraft/eddacraft-tui-blood/pull/7) at `9d1758d`.
- **Status:** Complete

### SPEC-003: Prove application-defined components with live data

- **Intent:** Test extensibility before committing to a dispatch design.
- **Expected Outcome:** A separate example registers a synthetic weather advisory list, lays out its children and renders a dashboard from changing readings. Bind a status, metric, table rows and the custom list from the same data object. Demonstrate an external renderer with no library source edits. Document how names resolve, how collisions fail and how unknown components degrade when validation is bypassed.
- **Validation:** `blood test -k custom_component` renders the same spec with two data sets and a missing path. Check changed values, safe fallback, sanitised props and identical results on repeated draw.
- **Dependencies:** SPEC-002, BASE-004
- Verification mapping: plans/verification/SPEC-003.md
- **Files:** `pkg/eddatui/spec_{registry,component,walk}.blood`, `examples/weather/`, [component guide](../../docs/components.md)
- **Evidence:** Six application tests cover registration, collisions, unknown types, changing and missing readings, safe callbacks and resize. The frozen 32 × 7 display shows both readings. Four initial built-ins share the bounded walker. The complete set remains with SPEC-004.
- **Integration:** [PR #9](https://github.com/eddacraft/eddacraft-tui-blood/pull/9) at `aaea84d`.
- **Status:** Complete

### SPEC-004: Render the base catalogue at each breakpoint

- **Intent:** Keep published specs legible across terminal widths.
- **Expected Outcome:** Implement Stack, Grid, Card, Separator, Heading, Text, Badge, StatusBadge, Alert, Progress, MetricCard and Table. Add line, bar and sparkline charts and mark HeatMap explicitly as a placeholder. Collapse grids and drop table columns predictably.
- **Validation:** `blood test -k catalogue_frames` compares styled cells for the public templates and synthetic charts. Exercise widths 99, 100, 159 and 160, zero-height areas, missing props and clipped tables. Track placeholders separately from implemented renderers.
- **Dependencies:** SPEC-003, QUAL-001
- Verification mapping: plans/verification/SPEC-004.md
- **Files:** pkg/eddatui/spec*.blood, pkg/eddatui/{table,nav_tests}.blood, docs/{catalogue,navigation}.md
- **Evidence:** Run catalogue_frames for the [three public templates](../../tests/fixtures/json_render) at four breakpoint widths and at 80×24, full and clipped tables, plot cells and an explicit HeatMap placeholder. Run data_navigation to check column boundaries in the interactive widget too.
- **Integration:** [PR #14](https://github.com/eddacraft/eddacraft-tui-blood/pull/14) at `448abcb`.
- **Status:** Complete
