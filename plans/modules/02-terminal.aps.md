# Terminal sessions and input

| ID | Priority | Status |
| --- | --- | --- |
| TERM | high | Complete |

**Last reviewed:** 2026-12-23

## Purpose

Keep one owner for terminal I/O while allowing applications to compose screens and drive their own event loops.

## In Scope

Lifecycle, key routing, pointer input, background work, platform qualification, optional CLI integration and program status.

## Work Items

### TERM-001: Exercise terminal entry and recovery under a pseudo-terminal

- **Intent:** Leave the caller's shell usable on every supported exit path.
- **Expected Outcome:** A session owns raw mode, alternate screen, cursor, paste and optional mouse reporting. Nested users borrow the session or receive a clean refusal before changing modes. Recover after partial entry, normal exit, interruption, suspend/resume and a runtime trap where supported. Provide a plain path for pipes and unsupported terminals.
- **Validation:** `blood test -k terminal_session` includes a child-process PTY transcript and before/after mode checks. Force an inner exit, failed entry and interruption. Confirm the outer session survives and final teardown runs once.
- **Dependencies:** BASE-001
- Verification mapping: plans/verification/TERM-001.md
- **Files:** `pkg/eddatui/session*.blood`, `examples/session_probe/`, `tests/terminal_session.py`, `docs/session.md`
- **Evidence:** One Linux integration test passed nine private PTY and pipe cases including failed entry, interruption, suspend and trap cleanup. Other platforms remain unverified.
- **Integration:** [PR #6](https://github.com/eddacraft/eddacraft-tui-blood/pull/6) at `eaf6d08`.
- **Status:** Complete

### TERM-002: Route input and schedule one update per tick

- **Intent:** Keep editing, navigation and animation predictable when the runtime redraws to settle focus.
- **Expected Outcome:** Separate state updates from drawing. Route keyboard, mouse, paste, resize and worker messages through a screen interface. Distinguish back, quit and reset on screen re-entry. Text entry accepts literal navigation keys and spaces. Consume borrowed paste data before buffer reuse. Coalesce wakes without dropping messages or busy polling at idle.
- **Validation:** `blood test -k event_trace` replays Tab, Shift-Tab, held keys, literal q, paste, resize, pointer input and a worker burst. Repeating a draw four times leaves the clock and actions unchanged. Closing the session releases waiting workers.
- **Dependencies:** BASE-002, TERM-001
- Verification mapping: plans/verification/TERM-002.md
- **Files:** `pkg/eddatui/{screen,wake,event_tests}.blood`, `examples/event_probe/`, `tests/{event_probe,probe_build}.py`, [event guide](../../docs/events.md)
- **Evidence:** Three Linux tests cover input, repeated draws, two bursts of 64 messages, timed idle, a private PTY and worker joins after observing blocked sends and receives. Real consoles remain unverified.
- **Integration:** [PR #8](https://github.com/eddacraft/eddacraft-tui-blood/pull/8) at `897c4f3`.
- **Status:** Complete

### TERM-003: Qualify the Windows wait and wake path

- **Intent:** Establish whether the pinned toolkit supports an interactive Windows session.
- **Expected Outcome:** Recheck [upstream issue 283](https://github.com/anomalyco/blood/issues/283) against the selected version. Provide a repeatable console probe covering the first wait, keyboard input, a background wake without input, resize and clean shutdown. Record outcomes per architecture. If unsupported, select plain output or return an explicit unsupported result before changing terminal state.
- **Validation:** `blood test -k windows_fallback` covers the unavailable path. Attach actual Windows console results before claiming interactive support. A cross-build or skipped run leaves that target unverified.
- **Dependencies:** TERM-002
- Verification mapping: plans/verification/TERM-003.md
- **Files:** pkg/eddatui/{session,windows_tests}.blood, examples/windows_probe, tests/windows_probe.py, docs/windows.md
- **Evidence:** See [the pinned wait trace and probe](../../docs/windows.md), windows_fallback and six private PTY cases. Windows x86-64 and arm64 remain untested on native consoles.
- **Integration:** [PR #11](https://github.com/eddacraft/eddacraft-tui-blood/pull/11) at `9628475`.
- **Status:** Complete

### TERM-004: Offer an optional CLI runner

- **Intent:** Let small programs reuse the session setup while larger programs keep their own argument parser.
- **Expected Outcome:** Support help, version, theme, config path, plain mode and first-level command handoff. Accept pre-parsed options. Keep diagnostics separate from machine-readable stdout.
- **Validation:** `blood test -k runner_contract` covers argument forwarding, unknown options, exit codes and piped streams. Help, version and plain mode never enter the alternate screen.
- **Dependencies:** BASE-004, TERM-002
- Verification mapping: plans/verification/TERM-004.md
- **Files:** `pkg/eddatui/runner*.blood`, `examples/runner_probe/`, `tests/runner_probe.py`, [runner guide](../../docs/runner.md)
- **Evidence:** Nine tests include 18 child invocations for help, version, plain output, exact argument handoff and separate streams, including handler exit 37 and failure. Interactive entry is simulated.
- **Integration:** [PR #10](https://github.com/eddacraft/eddacraft-tui-blood/pull/10) at `a66dc67`.
- **Status:** Complete

### TERM-005: Encode and negotiate OSC 7501 program status

- **Intent:** Give applications an opt-in way to report progress without taking over their I/O.
- **Expected Outcome:** Isolate the bounded encoder and incremental reply parser from terminal reads and writes. Validate tokens, scrub control and bidirectional formatting characters, preserve unrelated input and clear active status on exit. Unknown capability or timeout leaves ordinary text usable.
- **Validation:** `blood test -k program_status` compares public wire fixtures, including fragmented replies, invalid tokens, control characters, byte limits, unknown totals and final clear. Confirm redirected output contains no protocol bytes.
- **Dependencies:** TERM-001
- Verification mapping: plans/verification/TERM-005.md
- **Files:** `pkg/eddatui/osc*.blood`, `pkg/eddatui/program_status*.blood`, [status guide](../../docs/program-status.md)
- **Evidence:** Sixteen tests cover token and text boundaries, 511-byte frames, 1,024-byte replies, fragmented and unrelated input, timeout, redirection and final clear. No terminal or emulator support is inferred.
- **Integration:** [PR #9](https://github.com/eddacraft/eddacraft-tui-blood/pull/9) at `aaea84d`.
- **Status:** Complete
