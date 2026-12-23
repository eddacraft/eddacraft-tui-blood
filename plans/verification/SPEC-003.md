# SPEC-003 verification

Codex lead authored this mapping. Library maintainers own the obligations.
Use Blood 0.0.19, Clang 16+, APS 0.9.0 and Python 3.11+ on Linux x86-64.
Set `BLOOD_NO_VERDICT_CACHE=1`. Keep all inherited checks and PR gates,
including `blood pkg fetch`, `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `python3 tests/consumer.py` and
`git diff --exit-code -- package.lock`. Record results by revision in
dev-loop evidence and summarize counts, skips and bounds in the PR.

## Profile and scope

SPEC-003.1 follows the JSON contract at 8aaaf69 and the public
`src/json_render/component.rs` behaviour at Rust 694ef32.
Keep SPEC-001 and SPEC-002 checks and BASE-004 screen comparisons.
Use **example-test** via `blood test -k custom_component` for all obligations
at integration scope with the real public registry, parser, data binding,
render walk and grid. The only synthetic inputs are weather readings
and dashboard specifications. Use **static-analysis** via Git 2.x
`git grep -n . -- 'examples/weather/*' 'pkg/eddatui/spec*.blood'`
to inspect the public application boundary and helpers with no exclusions.
Build the separate package via `blood --frozen build weather.main -o .blood/weather`
and run `.blood/weather` to reproduce the two headless displays.

- **CUSTOM-NAME@1** (new, error) — Application-defined registration
  resolves exact case-sensitive names. Reject collisions with a built-in
  or registered name and show the first renderer still runs. Validate
  a spec with the extended catalogue, and draw an unknown type without
  validation as a safe placeholder without descending into its children.
  Record the intentional difference from Rust registry replacement.
- **CUSTOM-DATA@1** (new, value) — Use one immutable graph and a single
  context per draw. Check independent expected visible readings for a
  status, metric, table rows and custom advisory list for two datasets.
  Repeat each and compare full styled captures. Remove a path and require
  the documented missing-value fallback with no stale text. Run the
  executable and match the same changed readings.
- **CUSTOM-AREA@1** (inherited, state) — Inspect source to require the
  advisory renderer and its child layout live in the separate example,
  with no library special case. Record callback inputs and check nested
  sanitized keys and values at both stages. Assert exact bounded positions
  of two ordered child IDs and no paint outside the assigned area on
  resize. Empty and malformed advisory props must degrade predictably.

Assume cooperative application code and the documented component contract.
The rejected lists are empty. The same small consumer and its tests
prove extensibility and observable behaviour without separate mock
renderers. Full catalogue coverage and breakpoints belong to SPEC-004.

## Independent design review

Codex reviewers `/root/design_apps` and `/root/contract_apps` reviewed SPEC-003.1. Disposition **PASS**. No discrepancies.
