# FLOW-001 verification

Plan revision FLOW-001.1 follows the graph contract at 49f23d4. Codex
`/root/flowplan` authored this mapping. The library maintainers own all
four new obligations. Keep the [frame guarantees](BASE-002.md) and CI checks.

## Project profile

Use Linux x86-64, Blood 0.0.19, Clang 16+, APS 0.9.0 and Python 3.11+.
Run `blood pkg fetch`, then `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `blood test -k package_smoke`,
`blood test -k frame_harness` and `python3 tests/consumer.py`. Disable the
verdict cache with `BLOOD_NO_VERDICT_CACHE=1`. Keep revision-bound outputs
in dev-loop evidence and the observed table and decision in `docs/flow.md`.

- **example-test** runs `blood test -k graph_probe` through the real pinned
  [Mermaid](https://github.com/anomalyco/blood/tree/v0.0.19/pkg/mermaid)
  parser, layout, terminal grid and frame capture at integration scope.
  Use generated inputs, no live display or doubles. Unit cases exercise
  the measurer and defect counters independently.
- **observation** builds the headless probe once with
  `blood --frozen build graph_probe.main -o .blood/graph-probe`.
  An independent verifier runs
  `python3 tests/observe_graph.py .blood/graph-probe` on the tested head.
  Use a monotonic clock and Linux `wait4` per fresh child process. Exclude compilation. Include startup, parsing, layout, painting,
  capture and summary output. Report elapsed time and peak RSS for the
  whole process, without attributing either to layout alone.
- **acceptance-review** uses the independent dev-loop verifier and Git 2.x
  `git show HEAD:docs/flow.md` to check this revision’s recommendation
  against the recorded cases, tracked frames and observed process results.

## Obligations

- **FLOW-SCENE@1** (value) — The adapter preserves scene identity and
  reproduces terminal cells. Use integration example-test twice from fresh
  state at 80×24 for a directed diamond, a three-node cycle, two disconnected
  components, nested groups and a long label containing CJK, combining text
  and a joined emoji. Assert expected node keys and dense IDs, directed
  endpoint pairs, group parents and finite geometry. Compare both runs to
  saved frames for all five cases with regeneration steps. Use a unit
  example-test to compare the custom measurer’s advance against real
  Unicode grid output for the three cluster types. Record point-to-cell
  factors and rounding. Never treat a vector scene alone as a frame.
- **FLOW-LOSS@1** (value) — The probe exposes information lost in conversion.
  Apply both example-test scopes. Record per case distinct cells shared by
  different edges outside their common ports, cells where edges enter
  unrelated nodes or cross labels, and clipped or missing labels. Count
  before later paint can hide collisions. Check a synthetic crossing, a
  clear route and a narrow crop through a wide glyph with known counts.
  Require no broken continuations. Pin observed defect counts beside each
  saved frame, including known failures. These measures do not judge taste.
- **FLOW-COST@1** (operational) — Every case has bounded, reproducible
  resource observations. Use observation for three runs per case, checking
  successful exit and case identity, with a 30-second timeout per process.
  Report CPU, OS, compiler, build mode, dimensions, graph counts, elapsed
  range and peak RSS in KiB. Apply complementary integration example-test
  with an explicit four-node parser cap. Accept four isolated nodes and
  reject five with `LimitExceeded` of kind `Nodes`. Document configured
  input, edge, group, depth and grid limits separately from tested sizes.
  A missing reading or timeout is incomplete evidence. No latency target,
  allocation attribution or maximum feasible graph size is inferred.
- **FLOW-CHOICE@1** (judgement) — The recommendation accounts for every
  observed success and failure. Apply acceptance-review. Recommend reuse
  only when all five standard frames preserve topology and readable labels
  without unexplained collisions. For a failure, identify whether layout
  or quantisation caused it using the recorded geometry. Propose a dedicated
  layout only for a demonstrated limitation with a concrete remedy.
  Otherwise defer and identify the remaining uncertainty. Keep FLOW-002
  and FLOW-003 Draft pending a viable design and their APS dependencies.

Assume fixed public inputs, the pinned toolkit and a headless Unicode
grid. Keep interactive parity Missing after the probe. QUAL-001 reviews
feasibility and QUAL-002 owns platform measurements. Each rejected list
is empty. Five small fixtures and one shared probe keep maintenance and
review bounded. Direct process observation avoids a benchmark framework
and a performance threshold the roadmap never specified.

## Independent design review

Codex reviewers `/root/downstream` and `/root/api_bounds` reviewed FLOW-001.1. Disposition **PASS**. No discrepancies.
