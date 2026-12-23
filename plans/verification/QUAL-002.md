# QUAL-002 verification

Codex lead authored this mapping. Library maintainers own the obligations.
Use Blood 0.0.19, Clang 16+, APS 0.9.0 and Python 3.11+ on Linux x86-64.
Set `BLOOD_NO_VERDICT_CACHE=1`. Keep all inherited checks and PR gates,
including `blood pkg fetch`, `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `python3 tests/consumer.py` and
`git diff --exit-code -- package.lock`. Record results by revision in
dev-loop evidence and summarize counts, skips and bounds in the PR.

## Profile and scope

QUAL-002.2 follows the contract at 7107d91. Retain all inherited gates.
Use **example-test** at integrated scope through `blood test`, the
terminal observer and `blood test -k event_trace`. Use **benchmark** via
`python3 tests/qualify.py` after building the documented workload binary
with the pinned compiler. Use **observation** for every attempted build, headless and interactive
target. The independent verifier checks actual results against logs
and labels missing facilities untested. Apply **acceptance-review** by the independent verifier via Git
2.x `git show HEAD:docs/qualification.md`.

- **QUAL-MATRIX@2** (new, operational) — For both x86-64 and arm64 on
  Linux, macOS and Windows record compiler, OS, architecture, terminal,
  build, headless pass and skip counts, live console and recovery as
  separate observations. Check the six rows against logs. Preserve
  failures, unsupported paths and untested cells. A synthetic test,
  cross-build or PTY alone cannot qualify a physical console.
- **QUAL-CONSOLE@1** (new, operational) — Require recorded native
  evidence for each interactive support claim. Using the documented
  probe, check first wait, input, resize, worker wake during quiet
  input, interruption and restoration of modes and cursor. Record
  ordered events, version, final state and bounded timeout per case.
  Label Linux private PTY observations explicitly and inspect real
  termios before and after. If no live console is available mark it
  untested and withhold the corresponding claim.
- **QUAL-TRACE@1** (new, timing) — On the available native Linux target
  drive deterministic matched streaming, scrolling and overlay traces
  through the real render path. Fix viewport, times and events and
  verify stable outputs on replay. For each trace report sample count
  (at least 30 frames), monotonic per-frame median and nearest-rank p95,
  elapsed and CPU time over a separate idle wait of at least one second,
  process peak RSS in KiB and actual emitted byte counts excluding
  instrumentation. Record build mode, hardware, OS, terminal or sink,
  commands and boundaries including startup. Fail on missing samples,
  nonzero exit, mismatched output or timeout. Distinguish captured bytes
  from screen refresh and never infer allocation counts from RSS.

Assume public inputs, bounded processes and variable shared-host load.
Rejected lists are empty. A single driver and recorded observations
separate reproducibility from live behaviour without an arbitrary speed
threshold or another measurement framework.

## Independent design review

Codex reviewers `/root/review_kit` and `/root/ops_kit` reviewed QUAL-002.2. Disposition **PASS**. Revision 2 requires independent observation for every attempted target.
