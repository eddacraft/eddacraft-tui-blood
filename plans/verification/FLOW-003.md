# FLOW-003 verification

Codex lead authored this mapping. Library maintainers own the obligations.
Use Blood 0.0.19, Clang 16+, APS 0.9.0 and Python 3.11+ on Linux x86-64.
Set `BLOOD_NO_VERDICT_CACHE=1`. Keep all inherited checks and PR gates,
including `blood pkg fetch`, `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `python3 tests/consumer.py` and
`git diff --exit-code -- package.lock`. Record results by revision in
dev-loop evidence and summarize counts, skips and bounds in the PR.

## Profile and scope

FLOW-003.1 follows the contract at 7107d91. Conditional on a working
FLOW-002 graph and camera. Retain interaction and probe gates. Reference
Rust 694ef32 `src/flow/{session,diff,spotlight,elide}.rs`. Apply
**example-test** via `blood test -k graph_history` at integration scope
with fixed synthetic dependency graphs, public navigation APIs, actual
layout and complete styled frames. Apply **static-analysis** via Git 2.x
`git grep -n . -- 'pkg/**/*.blood'` to check stable IDs, rebuild and camera
restoration on all paths without exclusions.

- **HIST-RETURN@1** (inherited, state) — Start from a panned, zoomed
  non-fit view. Drill in twice and go back twice. Require exact camera,
  selection, expansion, visible labels and styled frame restoration at
  each depth including no fit call, and no mutation on empty back.
- **HIST-REBUILD@1** (inherited, state) — Reorder, insert and change
  nodes and edges, including duplicate labels with distinct IDs. Assert
  stable camera and surviving selection. Require documented deterministic
  fallback after removal and on empty rebuild. Check changed and unchanged
  highlights against hand-listed added, changed and removed identities,
  then clear and require a clean redraw.
- **HIST-DETAIL@1** (inherited, value) — Exercise spotlight around a
  selected dependency with neighbors and a disconnected node, verifying
  emphasis and restoration. Collapse a group, check hidden targets cannot
  be clicked and expand again. Trigger elision at the configured limit
  and one beyond, assert represented IDs, activate the elision and
  check restored nodes, edges and selection without losing the camera.

Assume stable caller IDs and deterministic layout. Rejected lists are empty.
A small graph with independent ID and cell oracles distinguishes stable
restoration from a fresh fit cheaply. No claim extends to arbitrary
workspace histories or large graph performance.

## Independent design review

Codex reviewers `/root/review_kit` and `/root/ops_kit` reviewed FLOW-003.1. Disposition **PASS**. No discrepancies.
