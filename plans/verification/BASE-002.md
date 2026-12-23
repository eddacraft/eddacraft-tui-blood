# BASE-002 verification

Plan revision BASE-002.1 follows the foundation contract at 49f23d4.
The BASE-002 planning agent authored this mapping. Library maintainers
own each obligation below.

## Project profile

Use Blood 0.0.19 and Clang 16+ on Linux x86-64. Keep the mandatory checks
`aps lint --strict` (APS 0.9.0), `blood check`, `blood --frozen check`,
`blood test -k package_smoke` and `python3 tests/consumer.py` (Python 3.11+).
Retain the BASE-001 checks for PKG-LOCK@1, PKG-LABEL@1 and PKG-MODE@1,
including inspection of grants and the headless call path.

- **example-test** runs `blood test -k frame_harness` against the real
  in-memory renderer with synthetic events and virtual time. No live TTY.
- **static-analysis** runs `git ls-files plans pkg tests` with Git 2.x and
  checks the tracked fixture definitions and documentation against the
  pinned public source. Inspect every reference frame, with no generated
  exclusions or suppressions.

Store command results, source checks and obligation revisions in dev-loop
evidence for the candidate head and summarize them in the PR.

## Obligations

- **FRAME-CELLS@1** (inherited, value) — Captures preserve every cell’s
  grapheme, foreground, background and modifiers, including styled blanks.
  Use integration example-test on styled and monochrome samples with
  expected cells and on a combining grapheme. Change foreground, background
  and modifiers independently on one cell. Each must break equality with
  the original even when all visible text matches. Assume the pinned grid’s
  colour model. Palette conversion belongs to BASE-004.
- **FRAME-WIDTH@1** (new, value) — Capture distinguishes a wide glyph’s
  leading and continuation cells from ordinary blanks. Use integration
  example-test to check widths 2, 0 and 1 in a small row and a unit
  example-test for a width-only mismatch on one cell. Assume the toolkit’s
  Unicode width policy. Broader segmentation coverage belongs to TEXT-001.
- **FRAME-REPLAY@1** (new, state) — Repeating a trace with explicit
  dimensions and controlled time reproduces all cells, focus and cursor.
  Use integration example-test to replay from two fresh instances and
  compare each step. Assert expected dimensions, an event-driven focus
  change, a clock-dependent update, and cursor visibility and position.
  Require inequality for isolated focus, cursor position and visibility
  changes. Assume deterministic application drawing. Host input and
  scheduling belong to TERM-002.
- **FRAME-SOURCE@1** (new, value) — At least two tracked public reference
  frames have reproducible inputs, provenance and source revision.
  Apply static-analysis to their source paths, revisions, coordinates,
  expected styles and regeneration steps. Complement with integration
  example-test comparing the painted samples against the stored expectations.
  Assume the Rust snapshot pinned in the roadmap is available for review.
  Claims cover the documented samples only. Broader parity remains in the
  roadmap matrix.

Each rejected list is empty. One small suite exercises all observable
differences and repeatability. Reusing two small reference samples limits
fixture maintenance and review. Source inspection covers provenance that
runtime tests alone cannot establish.

## Review

Independent reviewer `/root/design_ops` reviewed BASE-002.1 against 49f23d4.
Disposition **PASS**, no discrepancies. Run `blood pkg fetch` before checks.
