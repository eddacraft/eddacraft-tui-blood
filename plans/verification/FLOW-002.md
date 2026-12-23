# FLOW-002 verification

Codex lead authored this mapping. Library maintainers own the obligations.
Use Blood 0.0.19, Clang 16+, APS 0.9.0 and Python 3.11+ on Linux x86-64.
Set `BLOOD_NO_VERDICT_CACHE=1`. Keep all inherited checks and PR gates,
including `blood pkg fetch`, `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `python3 tests/consumer.py` and
`git diff --exit-code -- package.lock`. Record results by revision in
dev-loop evidence and summarize counts, skips and bounds in the PR.

## Profile and scope

FLOW-002.2 follows the contract at 7107d91. Conditional on FLOW-001
and QUAL-001 establishing a viable cell layout with readable labels.
Retain the five probe fixtures, session and event checks. Reference Rust
694ef32 `src/flow/{view,session}.rs`. Apply **example-test** via
`blood test -k graph_interaction` at integration scope with a synthetic
keyboard and pointer trace, the real public graph, layout, viewport and
grid. Use **static-analysis** via Git 2.x
`git grep -n . -- 'pkg/**/*.blood' 'examples/**/*.blood'` to inspect
coordinate transforms, clipping and ownership through all entry paths.

- **GRAPH-DRAW@1** (new, value) — At 80×24 check actual node labels,
  group boundaries, theme styles, directed endpoints and continuous routes
  for the five probe topologies with the documented long-label remedy.
  Require no lost clusters at readable zoom. Test clipped wide glyphs and
  intact adjacent sentinels at a translated origin and tiny and zero areas.
- **GRAPH-CAMERA@2** (inherited, state) — On a graph larger than the
  viewport verify fit after initial layout and stable redraw at the same
  size. Check zoom limits, pan both axes, fit again, zoom-to-read with
  legible selected label, and a resize. Compare camera state and hand-
  calculated cell witnesses at each transition. A resize cannot select a
  different ID by accident.
  Separately request zoom-to-read just after layout with fit pending,
  before first draw. Require the selected ID, centred position, read zoom
  and legible cells on the first visible frame and repeated same-size draws.
- **GRAPH-HIT@1** (inherited, state) — Use known visible cell coordinates
  independent of the hit test. Compare keyboard and click selections
  by stable ID and selected style after each transformation. Drag a node,
  inspect moved endpoints, require a hit at the new position and a miss at
  the old. Check background drag, clipped cells and release outside.
- **GRAPH-MOUSE@1** (inherited, state) — Exercise session activation,
  exit and re-entry with a real caller-owned session on a private Linux
  PTY. Require one enable and one matching disable per graph session,
  none on the plain path, restoration on interruption, no further graph
  callbacks after exit and no change to a surrounding owner on refusal.
  Check exact transcripts and flags under bounded waits.

Assume small generated graphs and the pinned width policy. Rejected lists
are empty. Reusing existing layout and PTY fixtures covers real coordinate
and lifecycle errors with no emulator dependency. Live display, arbitrary
graphs and throughput remain unqualified.

## Independent design review

Codex reviewers `/root/review_kit` and `/root/ops_kit` reviewed FLOW-002.2. Disposition **PASS**. Revision 2 checks zoom-to-read before first draw.
