# Parity with the Rust library

| ID | Priority | Status |
| --- | --- | --- |
| PAR | high | Complete |

**Last reviewed:** 2026-12-26

## Purpose

Measure consumer behaviour and expand the tested range of the Blood library.

## In Scope

Dashboard rendering, shared workloads, graph scale, reusable controls and native runners.
Publishing a release remains separate.

## Work Items

### PAR-001: Compare a bound dashboard with Rust

- **Intent:** Render a consumer dashboard in both libraries and make lost data visible.
- **Expected Outcome:** Exercise heading, badge, metrics, rows and custom warnings. Quantify frame differences at two sizes. Keep consumer files external.
- **Validation:** `python3 tests/dashboard.py` and the integrated checks and observations in the verification mapping.
- **Dependencies:** SPEC-004, BASE-002
- Verification mapping: plans/verification/PAR-001.md
- **Files:** examples/dashboard, tests/dashboard.{py,rs}, tests/reference.py, tests/reference/Cargo.lock, workspace.blood, docs/dashboard.md
- **Evidence:** The [gate summary comparison](../../docs/dashboard.md) found 814 differing cells at 160 × 64 and 116 at 40 × 16 on first paint. Replay changed the data and cleared the warning list. Styles remain unverified.
- **Integration:** [PR #20](https://github.com/eddacraft/eddacraft-tui-blood/pull/20) at `c7993ee`.
- **Status:** Complete

### PAR-002: Measure matched Rust and Blood workloads

- **Intent:** Make an honest comparison of rendering costs.
- **Expected Outcome:** Measure latency, CPU, memory and bytes on streaming, scrolling and overlay traces. Publish reproducible observations and limits.
- **Validation:** `python3 tests/compare.py` and the integrated checks and observations in the verification mapping.
- **Dependencies:** QUAL-002
- Verification mapping: plans/verification/PAR-002.md
- **Files:** examples/qualify, tests/{qualify,compare}.py, tests/compare.rs, docs/compare.md
- **Evidence:** Both implementations replayed [three 40-frame workloads](../../docs/compare.md). Streaming text matched. Scrolling and overlay text differed on each frame. ANSI bytes differed on every trace.
- **Integration:** [PR #20](https://github.com/eddacraft/eddacraft-tui-blood/pull/20) at `c7993ee`.
- **Status:** Complete

### PAR-003: Navigate a 250-node graph

- **Intent:** Match the reference impact graph node budget.
- **Expected Outcome:** Render and navigate a generated connected graph at the limit. Preserve bounded layout failure and reversible changes.
- **Validation:** `blood test` and the integrated checks and observations in the verification mapping.
- **Dependencies:** FLOW-003
- Verification mapping: plans/verification/PAR-003.md
- **Files:** pkg/eddatui/graph{,_detail,_draw,_scale_tests}.blood, docs/{graph,history}.md
- **Evidence:** The [scale tests](../../pkg/eddatui/graph_scale_tests.blood) reach the last of 250 nodes, restore exact views through history and elision, and preserve state on both node and layout rejection. The [separate probe](../../docs/graph.md) retains its earlier limit.
- **Integration:** [PR #21](https://github.com/eddacraft/eddacraft-tui-blood/pull/21) at `aa765f6`.
- **Status:** Complete

### PAR-004: Extend themes, widget composition and session ownership

- **Intent:** Let consumers share a terminal safely and reuse themed primitives.
- **Expected Outcome:** Cover eight reference badges, an unbranded theme and generic widget wrappers. Support scoped reuse while keeping the original nested-open refusal.
- **Validation:** `blood test` and the integrated checks and observations in the verification mapping.
- **Dependencies:** BASE-004, KIT-001, TERM-003
- Verification mapping: plans/verification/PAR-004.md
- **Files:** pkg/eddatui/{theme,status,shell,toast,wrapper,session}*, examples/session_probe, tests/terminal_session.py, docs/{theme,shell,session,forms,wrappers}.md
- **Evidence:** The [status tests](../../pkg/eddatui/status_tests.blood) cover eight meanings and the Failed synonym. [Two widget bodies](../../pkg/eddatui/wrapper_tests.blood) check composition. [PTY transcripts](../../tests/terminal_session.py) check nested reuse with mouse off and on, independent entry refusal and restoration.
- **Integration:** [PR #21](https://github.com/eddacraft/eddacraft-tui-blood/pull/21) at `aa765f6`.
- **Status:** Complete

### PAR-005: Exercise native runners beyond Linux x86-64

- **Intent:** Measure actual support for ARM64, macOS and Windows.
- **Expected Outcome:** Run hosted checks on the available targets and identify exactly what was compiled and executed. Preserve unsupported and untested cases.
- **Validation:** `blood check` and the integrated checks and observations in the verification mapping.
- **Dependencies:** QUAL-002
- Verification mapping: plans/verification/PAR-005.md
- **Files:** scripts/{emit-platforms,install-tools}.sh, tests/linked_app.py, .github/workflows/check.yml, docs/platforms.md
- **Evidence:** The [six-host results](../../docs/qualification.md) cover 235 tests on each Linux host, 25 on Apple silicon and native application runs on Intel macOS and both Windows hosts. Physical consoles remain untested.
- **Integration:** [PR #22](https://github.com/eddacraft/eddacraft-tui-blood/pull/22) at `276a006`.
- **Status:** Complete
