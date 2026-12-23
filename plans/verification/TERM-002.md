# TERM-002 verification

Codex lead authored this mapping. Library maintainers own the obligations.
Use Blood 0.0.19, Clang 16+, APS 0.9.0 and Python 3.11+ on Linux x86-64.
Set `BLOOD_NO_VERDICT_CACHE=1`. Keep all inherited checks and PR gates,
including `blood pkg fetch`, `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `python3 tests/consumer.py` and
`git diff --exit-code -- package.lock`. Record results by revision in
dev-loop evidence and summarize counts, skips and bounds in the PR.

## Profile and scope

TERM-002.3 follows the terminal contract at 8aaaf69 and Rust 694ef32
`src/surface.rs`. Retain TERM-001 session checks and BASE-002 frames.
Run **example-test** with `blood test -k event_trace` for each case,
using a synthetic application and input, real routing and in-memory grids.
Use **static-analysis** as a complement via Git 2.x
`git grep -n . -- 'pkg/eddatui/*.blood'`, inspecting routing, channel waits,
shutdown and drawing for terminal ownership, missing queue drains or busy
loops, without exclusions. All claims assume the pinned POSIX wake backend.

## Obligations

- **EVENT-KEY@1** (inherited, value) — A screen receives navigation
  separately from free text. At integration scope replay Tab and Shift-Tab,
  key down, repeat and release. Require repeated navigation to move and repeated text to insert,
  reversed traversal and no release action. Check h, j, k, l, q and space
  as literal insertions in edit mode and left, down, up, right, quit and toggle respectively outside it.
  Require distinct back and quit, with exactly one reset on re-entry.
- **EVENT-DRAW@1** (new, state) — One tick updates once regardless of
  redraw count. At integration scope replay a resize, pointer press and
  paste, then overwrite the original input storage. Assert updated
  dimensions, pointer target and unchanged pasted text. Compare four
  repeated draws with one for equal frame, time, accumulated actions and
  update count. Check a subsequent tick advances state just once.
- **EVENT-WAKE@1** (new, state) — The event pump coalesces notifications
  without losing worker messages. At native integration scope use a real
  channel and worker with a synchronized burst of at least 64 IDs, drain
  all exactly once and compare ordered IDs at the screen callback with the producer sequence. Confirm a coalesced wake and successful
  re-arm with a second wave. Check idle uses a blocking wait and times
  out without updates. Inspect wait and drain calls with static-analysis.
- **EVENT-CLOSE@1** (new, state) — Session shutdown releases a worker
  awaiting work or capacity. Exercise each supported blocking direction
  separately. Serialize the real wake tests to keep one live owner. At native integration scope establish a
  registered wait via a channel waiter signal or independent observation of a blocked worker before shutdown in each direction. Queue fullness and pre-call readiness alone are insufficient. Close the session and require successful join within a
  bounded watchdog. Require no orphan task, no later delivery to a new
  session, and a working subsequent open. Complement with static-analysis.

The rejected lists are empty. Reusing the in-memory driver and one
synchronized channel exercise keeps fixtures small while a pure trace
cannot show wake or close behaviour. Only these schedules and synthetic
inputs are sampled. Windows waits belong to TERM-003, platform timing to QUAL.

## Independent design review

Codex reviewers `/root/downstream` and `/root/api_bounds` reviewed TERM-002.3. Disposition **PASS**. Revision 3 covers repeated keys and distinguishes a blocked worker from an about-to-wait worker. Revision 2 corrected toggle and ordered screen delivery.
