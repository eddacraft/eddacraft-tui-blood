# TEXT-003 verification

Codex lead authored this mapping. Library maintainers own the obligations.
Use Blood 0.0.19, Clang 16+, APS 0.9.0 and Python 3.11+ on Linux x86-64.
Set `BLOOD_NO_VERDICT_CACHE=1`. Keep all inherited checks and PR gates,
including `blood pkg fetch`, `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `python3 tests/consumer.py` and
`git diff --exit-code -- package.lock`. Record results by revision in
dev-loop evidence and summarize counts, skips and bounds in the PR.

## Profile and scope

TEXT-003.1 follows 8aaaf69. Retain TERM-002, BASE-004, TEXT-001 and TEXT-002
checks. Use **example-test** via `blood test -k streaming_replay` at
integration scope, with fixed synthetic text, virtual times, panel movements
and explicit resize events. Compare actual headless frames with an
independent fresh layout of the same accumulated input at every step.
Use **benchmark** at integration scope via
`blood --frozen build stream.main -o .blood/stream` then
`python3 tests/observe_stream.py .blood/stream`. Keep measured and
synthetic clocks separate.

- **STREAM-FRAME@1** (new, value) — Exercise the separate public example
  with a styled feed, moving excluded panel, full shell and event routing.
  At each tick check complete styled cells, focus and cursor against
  uncached reconstruction. Assert the expected pane bounds, text and
  no overlap, including after shrink and expansion. Repeat the trace from
  fresh state and require identical results without timing fields.
- **STREAM-WORK@1** (new, value) — Require explicit counters for actual
  measurements and layout recomputations per frame. Check cold work,
  unchanged warm frames with no remeasurement or reflow, a nonempty append
  reusing measured prefixes, and panel moves and resizes that relayout
  without remeasuring text. Compare against fresh layout work.
- **STREAM-COST@1** (new, timing) — Benchmark matched fresh and cached
  inputs and the same grid sizes with at least 30 samples per cold, warm
  and append class. Record monotonic frame durations separately from
  startup, median and nearest-rank p95, per-process peak RSS in KiB via
  Linux wait4 and counts. Publish workload, build profile, CPU, OS, tools,
  sample counts, command and limitations. Require complete samples and
  equal outputs. No speedup threshold. Never infer per-frame allocations
  from process RSS. Bound the observation with a timeout and report
  incomplete measurements separately.

Assume fixed input and a shared Linux host with variable scheduling.
The rejected lists are empty. One recorded trace supports both equality
and cost comparisons without an external benchmark framework.
Live terminal output and cross-platform results remain with QUAL.

## Independent design review

Codex reviewers `/root/design_apps` and `/root/contract_apps` reviewed TEXT-003.1. Disposition **PASS**. No discrepancies.
