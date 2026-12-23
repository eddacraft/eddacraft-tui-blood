# TERM-003 verification

Codex lead authored this mapping. Library maintainers own the obligations.
Use Blood 0.0.19, Clang 16+, APS 0.9.0 and Python 3.11+ on Linux x86-64.
Set `BLOOD_NO_VERDICT_CACHE=1`. Keep all inherited checks and PR gates,
including `blood pkg fetch`, `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `python3 tests/consumer.py` and
`git diff --exit-code -- package.lock`. Record results by revision in
dev-loop evidence and summarize counts, skips and bounds in the PR.

## Profile and scope

TERM-003.1 follows 8aaaf69 and the session and event-trace mappings.
Use **static-analysis** via Git 2.x to inspect the locked
`pkg/terminal/wake.blood` and `pkg/tui/engine/{host,settle}.blood`
and GitHub CLI 2.x `gh issue view 283 --repo anomalyco/blood` for context.
Inspect all entry paths and target checks without exclusions.
Use **example-test** via `blood test -k windows_fallback` at unit and
integration scope with explicit synthetic platform facts. Use
**observation** only to qualify actual support, per the protocol below.

- **WIN-WAIT@1** (new, error) — Identify whether the pinned target can
  open a wake channel and wait for both host and worker. Apply static-analysis.
  Check both architecture gates, open, first wait and negative return
  handling, recording source revision and issue state separately.
- **WIN-SAFE@1** (new, state) — If the path is unavailable return an
  explicit unsupported result or select plain before terminal mutation.
  Apply example-test to x86-64 and arm64 inputs, matching a documented
  result, zero host entries, no protocol bytes, and a POSIX positive
  control. Verify the real entry path uses this guard with static-analysis.
- **WIN-PROBE@1** (new, value) — Supply reproducible probe instructions
  covering startup, first wait, key, independent worker wake without
  input, resize and teardown. Inspect the probe with static-analysis and
  example-test its unavailable outcome. Record each target separately.
  Native qualification requires independent observation in each live
  Windows console using the pinned Blood build of the documented probe.
  Record console, architecture, OS, compiler, event ordering and mode
  restoration over one bounded session. Missing facilities mean untested,
  never support. No native observation is claimed for an unsupported path.

Assume the pinned standard library and platform selection. Rejected lists
are empty. A source trace and synthetic branch checks suffice to reject an
unsupported path cheaply. Only a live run can qualify a target under QUAL.

## Independent design review

Codex reviewers `/root/design_apps` and `/root/contract_apps` reviewed TERM-003.1. Disposition **PASS**. No discrepancies.
