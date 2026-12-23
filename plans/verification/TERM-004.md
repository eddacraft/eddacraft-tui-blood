# TERM-004 verification

Codex lead authored this mapping. Library maintainers own the obligations.
Use Blood 0.0.19, Clang 16+, APS 0.9.0 and Python 3.11+ on Linux x86-64.
Set `BLOOD_NO_VERDICT_CACHE=1`. Keep all inherited checks and PR gates,
including `blood pkg fetch`, `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `python3 tests/consumer.py` and
`git diff --exit-code -- package.lock`. Record results by revision in
dev-loop evidence and summarize counts, skips and bounds in the PR.

## Profile and scope

TERM-004.2 follows 8aaaf69 and Rust 694ef32 `src/runner.rs`. Retain event
and shell checks. Apply **example-test** via `blood test -k runner_contract`
to all obligations, using synthetic UTF-8 arguments, a recording command
handler and a real child process for pipe cases. Complement with
**static-analysis** via Git 2.x `git grep -n . -- 'pkg/eddatui/*.blood'`
of dispatch order and all terminal entry points, with no exclusions.

- **RUN-ARGS@1** (inherited, value) — Check the global envelope at unit
  scope. Support -h, --help, -V, --version, --theme, --config and --no-tui.
  For a named command preserve every later token including --help, --,
  unknown flags, empty and spaced arguments. Show first-command default
  and exact config path handoff. The application owns config loading.
- **RUN-CALL@2** (inherited, state) — Integration cases route equivalent
  pre-parsed and parsed inputs to the same handler once with identical
  options, theme, mode and arguments. Unknown commands, no registered
  commands, missing values and unknown globals produce typed diagnostics
  without dispatch. Inspect short-circuits before terminal entry.
  For both entry paths, propagate handler exit 37 and a handler error.
  Compare exact exit codes and stdout and stderr separately.
- **RUN-PLAIN@1** (inherited, operational) — Apply **simulation** at
  integration scope via the same command and toolchain. Use a synthetic
  output-mode flag, a terminal-entry counter and captured child pipes.
  Help, version, redirected output and explicit plain mode must leave
  entry count zero and produce only expected stdout and a successful
  exit. Require nonzero exit with diagnostics only on stderr for unknown
  flags. Check no terminal sequences on either stream. A simulated
  interactive case must reach the entry callback exactly once.
  The simulation has no clock. Bound each child wait to ten seconds
  after compilation, terminating and collecting any timed-out child.

Assume known UTF-8 argv and local fixtures. The rejected lists are empty.
The callback confirms handoff and the child checks observable streams.
Application-specific parsing, non-UTF-8 paths and physical terminals are
outside this sample. Interactive evidence belongs to QUAL.

## Independent design review

Codex reviewers `/root/design_apps` and `/root/contract_apps` reviewed TERM-004.2. Disposition **PASS**. Revision 2 covers handler error propagation and bounded child waits.
