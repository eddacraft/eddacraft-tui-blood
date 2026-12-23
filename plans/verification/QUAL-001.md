# QUAL-001 verification

Codex lead authored this mapping. Library maintainers own the obligations.
Use Blood 0.0.19, Clang 16+, APS 0.9.0 and Python 3.11+ on Linux x86-64.
Set `BLOOD_NO_VERDICT_CACHE=1`. Keep all inherited checks and PR gates,
including `blood pkg fetch`, `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `python3 tests/consumer.py` and
`git diff --exit-code -- package.lock`. Record results by revision in
dev-loop evidence and summarize counts, skips and bounds in the PR.

## Profile and scope

QUAL-001.3 follows 7107d91 and the f618d55 graph probe. Use **example-test** at system
scope to replay the public Linux examples. Build each executable via
`blood --frozen build NAME.main -o .blood/NAME`, replacing NAME with
status, stream, weather and graph_probe. Follow the tracked instructions
for each. Run the shell and weather binaries, both Python observers
(`python3 tests/observe_stream.py .blood/stream` and
`python3 tests/observe_graph.py .blood/graph_probe`) and
`python3 tests/terminal_session.py` for the session probe.
Apply **acceptance-review** by the fresh independent verifier at project
scope via Git 2.x `git show HEAD:docs/feasibility.md`, `aps graph`
and `aps lint --strict`. Keep the five existing mappings and their gates.

- **FEAS-REPLAY@2** (new, value) — On the integrated revision each
  scenario reproduces its recorded outcome or reports a discrepancy.
  Check status row text at 80×8, fresh versus cached streaming outputs
  and counts, two distinct weather readings, the five graph captures and wrapped comparison
  with their recorded defect counts and all nine session exit and
  restoration cases. Compare timing and RSS only for completeness.
  Retain failures and distinguish unobserved physical terminal behaviour.
- **FEAS-WRAP@2** (new, value) — Apply integration **example-test**
  through `blood test -k graph_probe` on the real Mermaid and terminal
  conversion path. Keep the original failing Unicode frame and wrapped
  comparison. Before proposing bounded pre-wrapping, exercise a branching
  graph of at least six nodes and a nested graph with long joined and
  double-width labels. For the larger fixtures cap both parser and layout
  at 12 nodes. Retain the four-node acceptance and five-node rejection
  case under the original limit. Use a finite canvas and narrower
  translated crops. Check stable IDs and endpoints, group hierarchy,
  complete readable reconstructed strings on the canvas, distinct arrows,
  unbroken clusters and the existing pre-paint loss counters. Verify each
  offscreen label becomes readable in a documented crop and that a crop
  through a wide glyph cannot introduce a broken continuation. Keep
  fixtures deterministic. Document limits, record actual failures and
  defer if no viable approach preserves labels and routes.
- **FEAS-DECIDE@3** (new, judgement) — For each of the five features
  the review states a recommendation, linked inputs and observed result,
  limits and the next APS step. Demand an explicit reason for every
  missing observation. Reject any recommendation inconsistent with
  the replay, including claims beyond the tested platform. Check the
  full dependency graph, moving unviable follow-ups and their dependent
  work to Draft. For graph work require a tested remedy and distinguish
  the original fixed viewport from bounded wrapped content plus a camera.
  Have the independent verifier trace every expected source to destination
  in each saved dense frame. Defer if any route is broken or ambiguous.
  A probe alone cannot establish interactive parity.

Assume fixed public cases on a shared machine. Rejected lists are empty.
One integrated replay and an independent reading cover the measurements
and decisions without reproducing all component tests in a second harness.
Other platform qualification and installation remain open.

## Independent design review

Codex reviewers `/root/review_kit` and `/root/ops_kit` reviewed QUAL-001.3. Disposition **PASS**. Revision 3 adds the wrapped case, separate bounded parser and layout limits and a mandatory independent reading of every route.
