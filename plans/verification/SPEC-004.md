# SPEC-004 verification

Codex lead authored this mapping. Library maintainers own the obligations.
Use Blood 0.0.19, Clang 16+, APS 0.9.0 and Python 3.11+ on Linux x86-64.
Set `BLOOD_NO_VERDICT_CACHE=1`. Keep all inherited checks and PR gates,
including `blood pkg fetch`, `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `python3 tests/consumer.py` and
`git diff --exit-code -- package.lock`. Record results by revision in
dev-loop evidence and summarize counts, skips and bounds in the PR.

## Profile and scope

SPEC-004.1 follows the contract at 7107d91. Retain all preceding SPEC
checks. Use **example-test** via `blood test -k catalogue_frames` with
public templates, their data and focused synthetic cases on the real
headless driver. Use **static-analysis** via Git 2.x
`git grep -n . -- 'pkg/eddatui/spec*.blood'` for every dispatch,
fallback and clip path with no exclusions. Reference Rust 694ef32
`src/json_render/{responsive.rs,components}`.

- **CAT-BASE@1** (inherited, value) — At integration scope require
  independently specified glyph, position and style witnesses for
  Stack, Grid, Card, Separator, Heading, Text, Badge, StatusBadge, Alert,
  Progress, MetricCard and Table. Compare repeat styled captures for
  all three public templates at widths 99, 100, 159 and 160. Check
  expected content in each capture. Reject accidental placeholders.
- **CAT-SIZE@1** (inherited, value) — At unit and integration scope
  classify 99 as narrow, 100 and 159 medium, 160 wide. Use the local
  area width. Collapse narrow grids, verify multi-column order otherwise
  and drop trailing table columns according to 12 cells per column
  with a minimum of one for nonempty schemas. Check 0, 1, 23, 24 and
  generous widths, clipped rows, resize and wide label boundaries.
  Empty areas do nothing. Invalid or missing props produce the documented
  fallback. Sentinels outside a nonzero-origin area must survive.
- **CAT-CHART@1** (inherited, value) — At integration scope require
  distinct, independently expected plotted cells and styles for line,
  bar and sparkline charts with rising and falling samples, zero span,
  empty data and narrow bounds. Require an explicit HeatMap placeholder
  distinct from an unknown component. Check actual registration and
  traversal use the same bounded public render path.

Assume fixed templates and synthetic numeric inputs. Rejected lists are
empty. Focused cell witnesses distinguish incorrect but stable rendering
without maintaining a large snapshot corpus. Exact Rust styling parity
beyond those witnesses and live display behaviour remain unverified.

## Independent design review

Codex reviewers `/root/review_kit` and `/root/ops_kit` reviewed SPEC-004.1. Disposition **PASS**. No discrepancies.
