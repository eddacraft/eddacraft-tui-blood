# TERM-001 verification

Plan revision TERM-001.1 follows the terminal contract at 49f23d4 and
the Rust 0.6.0 reference at 694ef32d9cdef586d4d8a3bcb242318320c90c07
(`src/lifecycle.rs`, `tests/lifecycle_nested.rs` and
`tests/lifecycle_panic.rs`). Author is Codex `/root/termplan`.
Library maintainers own every obligation. Keep the [BASE-001](BASE-001.md)
obligations PKG-LOCK@1, PKG-LABEL@1 and PKG-MODE@1 and their checks.

## Project profile

Use Linux x86-64 with devpts, job control, Python 3.11+, Clang 16+,
Blood 0.0.19 and APS 0.9.0. From a clean checkout run `blood pkg fetch`,
`aps lint --strict`, `blood check`, `blood --frozen check`,
`blood test -k package_smoke`, `python3 tests/consumer.py`,
`blood test -k terminal_session` and `blood test`. Keep all CI checks.
Set `BLOOD_NO_VERDICT_CACHE=1` and verify execution counts. Keep command
results, bounded synthetic transcripts, child statuses and mode comparisons
by obligation and revision in dev-loop evidence. Summarize skips in the PR.

- **example-test** runs `blood test -k terminal_session` at integration
  scope. A Blood test invokes Python through the real process service and
  requires success and a completion record for every case. Python builds
  the candidate's Blood probe in a disposable workspace with the same
  sources and lock, then drives its public session API on private PTYs
  and pipes. No mocked terminal. Bound waits, synchronize on markers,
  reap every child and treat timeouts or missing observations as failures.
- **static-analysis** uses Git 2.x `git grep -n . -- '*.blood' '*.py'`
  alongside the frozen check. Inspect all session, probe and headless
  sources and manifests for explicit entry, a single teardown owner,
  return of host errors, documented grants and test-only process use.
  No generated exclusions or suppressions. This complements state checks
  where transient or repeated operations would be invisible after exit.

## Obligations

- **TERM-OWNER@1** (inherited, state) — Only the outer session owns
  terminal modes. Apply both methods. With mouse off and on, require
  raw settings while live and one alternate-screen entry, cursor hide,
  bracketed paste enable and only requested mouse enables. Exercise an
  inner attempt and exit. Accept a borrow or documented refusal before
  mutation. Require no intervening mode toggles, a still-raw outer owner
  that can write again, then one matching teardown per active mode and
  exact restoration of saved termios and descriptor flags on normal exit.
  This samples sequential nesting, with no claim about concurrent owners.
- **TERM-ROLLBACK@1** (inherited, error) — Failed partial entry reports
  failure and permits retry. Apply both methods with a writable input PTY
  and read-only output descriptor for the same tty. Require a failed first
  mode write after raw entry, restored termios and flags, then successful
  entry and one teardown in the same process. The sampled failure covers
  a rejected write, leaving persistent device loss outside the guarantee.
- **TERM-INTERRUPT@1** (new, state) — A live session restores the caller's
  terminal when interrupted. Apply example-test to SIGINT sent to a ready
  child. Require the documented interruption status, one teardown and
  matching saved settings. This does not cover uncatchable signals.
- **TERM-SUSPEND@1** (new, state) — Suspension releases modes and resume
  re-enters once. Apply example-test in a non-orphaned child process
  group. Send SIGTSTP, observe stopped status and restored settings,
  send SIGCONT, check renewed raw mode and forward sequences, then
  require one final teardown and restored settings on exit. This tests
  one cycle with a live PTY, leaving native platform coverage to QUAL-002.
- **TERM-TRAP@1** (inherited, crash) — The tested native runtime trap
  terminates the child while restoring the caller's terminal. Apply
  example-test to a deliberate Blood trap after an active marker.
  Require trap-specific evidence, abnormal exit, one teardown and
  restored settings. A normal error return cannot stand in for a trap.
  Document unsupported runtimes explicitly under QUAL-002.
- **TERM-PLAIN@1** (new, state) — Pipes and unsupported terminals avoid
  interactive entry. Apply both methods to redirected stdin, redirected
  stdout and a PTY with TERM=dumb. Require the expected plain text,
  successful completion, no terminal control bytes on either stream and
  unchanged settings on each attached tty. Other platforms remain with
  TERM-003 and QUAL-002.

Assume the pinned runtime's POSIX host, working signal delivery and a
drainable PTY except for the intentional write failure. Missing facilities
cannot establish a pass. PTY bytes check the protocol, leaving visual
emulator behavior to platform qualification. Each rejected list is empty.
One shared probe and standard-library observer minimize build and upkeep
cost while making independent kernel-state and wire checks possible.

## Independent design review

Codex reviewers `/root/bounds` and `/root/contracts` reviewed TERM-001.1. Disposition **PASS**. No discrepancies. Confirm EBADF and inspect the pinned host entry order.
