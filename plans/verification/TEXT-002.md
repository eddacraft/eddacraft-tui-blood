# TEXT-002 verification

Codex lead authored this mapping. Library maintainers own the obligations.
Use Blood 0.0.19, Clang 16+, APS 0.9.0 and Python 3.11+ on Linux x86-64.
Set `BLOOD_NO_VERDICT_CACHE=1`. Keep all inherited checks and PR gates,
including `blood pkg fetch`, `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `python3 tests/consumer.py` and
`git diff --exit-code -- package.lock`. Record results by revision in
dev-loop evidence and summarize counts, skips and bounds in the PR.

## Profile and scope

TEXT-002.1 follows 8aaaf69 and Rust 694ef32 `src/pretext/{layout,exclusion}.rs`
and `src/widgets/pretext.rs`. Retain TEXT-001 preparation and the BASE-002
frame checks. Apply **example-test** via `blood test -k pretext_layout` to
every case, using the actual prepared text and a terminal grid with
synthetic shapes. Complement cache checks with **static-analysis** via
Git 2.x `git grep -n . -- 'pkg/eddatui/*.blood'` of cache keys,
invalidation and pass counts, without exclusions.

## Obligations

- **LAY-BAND@1** (inherited, value) — Compute one available horizontal
  band per row. Check unit cases for off-screen and zero-sized rectangles,
  overlapping and contained zones in both orders, full coverage, and
  left and right boundaries together. In a width-12 row, [0,3), [2,5)
  and [9,12) leave [5,9). A circle at (4,3) radius 2 excludes [2,6)
  on row 3, [2,6) on row 2 after outward rounding, and nothing at
  tangency or radius zero. Use the first gap after the left union.
- **LAY-RUN@1** (inherited, value) — Layout positions styled runs within
  their bands and preserves whole clusters. Integration cases cover hard
  breaks, styled mid-word spans, a long word starting after a shorter one,
  a CJK character wider than a band and a joined emoji across a style
  change. Check positions and independent expected cells, including blank
  and continuation widths, in a sentinel-filled grid. No drawing or
  clearing may affect reserved cells. Move a wide glyph to a fitting row.
- **LAY-OVER@1** (inherited, state) — Report the first incompletely
  positioned word when the configured row budget runs out. At unit and
  integration scope require termination and explicit overflow for a fully
  covered area, a glyph too wide for every row, a partially fitted long
  word and a zero area with visible input. No overflow for an exact fit
  or empty text. Preserve the full source across clipping and resize.
- **LAY-CACHE@1** (inherited, state) — Identical draws reuse the same
  layout. At integration scope compare pass counts and complete captures
  to fresh draws with the same inputs. Require cache hits after warm-up
  and recomputation on width, height when bounded, content (including a
  space changed to a break), style, moved exclusion and width-policy
  changes. Shrink and erase text without stale cells. Inspect cache keys
  and count actual recomputations.

Assume bounded grid dimensions and the pinned width policy. The rejected
lists are empty. Small analytic shapes and reused captures make offsets and
stale pixels observable with little maintenance. These cases do not estimate
cost or cover all shape combinations. TEXT-003 owns performance observation.

## Independent design review

Codex reviewers `/root/downstream` and `/root/api_bounds` reviewed TEXT-002.1. Disposition **PASS**. No discrepancies.
