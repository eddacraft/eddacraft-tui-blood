# MEDIA-001 verification

Codex lead authored this mapping. Library maintainers own the obligations.
Use Blood 0.0.19, Clang 16+, APS 0.9.0 and Python 3.11+ on Linux x86-64.
Set `BLOOD_NO_VERDICT_CACHE=1`. Keep all inherited checks and PR gates,
including `blood pkg fetch`, `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `python3 tests/consumer.py` and
`git diff --exit-code -- package.lock`. Record results by revision in
dev-loop evidence and summarize counts, skips and bounds in the PR.

## Profile and scope

MEDIA-001.1 follows 8aaaf69 and the Rust 694ef32
`src/widgets/big_banner.rs` alignment and colour controls. Keep BASE-004
theme tests and the BASE-002 frame checks. Apply **example-test** via
`blood test -k banner_cells` to each obligation at integration scope with
a real in-memory grid and the public theme API. Use original block glyphs
and document the covered repertoire.

- **BANNER-ALIGN@1** (inherited, value) — A heading can be left aligned,
  centred or right aligned at two block sizes. At exact fit and at odd
  and even widths with spare space, check the first and last painted
  columns, internal gaps and a known letter pattern against independent
  expectations. Check application accent and ordinary foreground styles.
- **BANNER-CLIP@1** (new, value) — Render only inside the target area.
  Exercise zero width and height, nonzero origins, partially off-grid
  rectangles and a narrower redraw over previous output. Require no
  changes to surrounding sentinel cells and no stale heading strokes.
- **BANNER-FALLBACK@1** (new, value) — Unsupported input or insufficient
  space yields a clipped plain heading. Check an unsupported symbol, a
  joined emoji, a combining sequence, insufficient height, one column
  short of the block size and a narrow cut through a wide glyph.
  Require complete clusters and no broken continuation cells. Empty
  input paints no glyphs.

Assume Unicode cells under the pinned toolkit policy. The rejected lists
are empty. A few analytic patterns and reused captures cover geometry
and fallback cheaply. Font appearance on physical terminals is untested
and remains with QUAL-002.

## Independent design review

Codex reviewers `/root/downstream` and `/root/api_bounds` reviewed MEDIA-001.1. Disposition **PASS**. No discrepancies.
