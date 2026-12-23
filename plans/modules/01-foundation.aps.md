# Package, test harness and first screen

| ID | Priority | Status |
| --- | --- | --- |
| BASE | high | Complete |

**Last reviewed:** 2026-12-23

## Purpose

Give contributors a reproducible way to build the library and compare what users see in a terminal.

## In Scope

Package boundaries, test fixtures, continuous integration and a small screen using the public API.

## Work Items

### BASE-001: Build a library and a separate example consumer

- **Intent:** Prove a new Blood application can depend on the library.
- **Expected Outcome:** Pin a released Blood toolchain, commit manifests and lock data, and document the required capabilities and FFI grants. A separate example imports the package and draws a label into a headless grid using only public APIs. Importing the package must leave terminal modes unchanged.
- **Validation:** `blood check && blood test -k package_smoke` from a clean checkout. Build the documented example and verify its label and exit status without a TTY.
- Verification mapping: plans/verification/BASE-001.md
- **Files:** `pkg/eddatui/`, `examples/label/`, `workspace.blood`, `package.lock`, `tests/consumer.py`, `README.md`
- **Evidence:** Linux x86-64 with Blood 0.0.19 and Clang 20.1.8 passed one package test and both consumer checks without skips. Interactive platforms remain unverified.
- **Integration:** [PR #2](https://github.com/eddacraft/eddacraft-tui-blood/pull/2) at `b5eb645`.
- **Status:** Complete

### BASE-002: Compare cells, styles and input deterministically

- **Intent:** Detect a misplaced cursor or lost status colour even when the visible text is unchanged.
- **Expected Outcome:** A reusable harness captures graphemes, continuation cells, foreground, background, modifiers, focus and cursor. It accepts synthetic events, explicit dimensions and controlled time. Store a small set of public reference frames with source revision, provenance and regeneration steps.
- **Validation:** `blood test -k frame_harness` detects deliberate single-cell style, width and cursor differences. Identical event traces produce identical captures on repeat runs.
- **Dependencies:** BASE-001
- Verification mapping: plans/verification/BASE-002.md
- **Files:** `pkg/eddatui/frame.blood`, `pkg/eddatui/frame_tests.blood`, `docs/frames.md`, manifests and lockfile
- **Evidence:** Six native frame tests passed without skips on Linux x86-64. Both 12-cell reference crops matched, and replay detected isolated width, style, focus and cursor changes.
- **Integration:** [PR #4](https://github.com/eddacraft/eddacraft-tui-blood/pull/4) at `8aaaf69`.
- **Status:** Complete

### BASE-003: Check contributions in a clean environment

- **Intent:** Make package and roadmap checks repeatable for outside contributors.
- **Expected Outcome:** Document local commands and run pinned toolchain checks, tests and APS lint on pull requests. Use read-only permissions and public inputs. Keep skipped platform checks visible.
- **Validation:** `aps lint --strict && blood check && blood test` locally. Confirm the same checks run on a pull request without repository secrets and that a failing fixture fails the test job.
- **Dependencies:** BASE-001
- Verification mapping: plans/verification/BASE-003.md
- **Files:** `.github/workflows/check.yml`, `scripts/install-tools.sh`, `README.md`
- **Evidence:** [Clean job](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51260909381) passed all seven native tests, both process checks and strict lint with zero test skips. [Negative control](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51260280549) failed on `ci_rejects_failing_fixture` after setup, lint and package checks passed. The probe was closed unmerged. Linux arm64, macOS, Windows and live consoles are skipped.
- **Integration:** [PR #4](https://github.com/eddacraft/eddacraft-tui-blood/pull/4) at `8aaaf69`.
- **Status:** Complete

### BASE-004: Render a themed shell and status screen

- **Intent:** Establish the theme override and screen composition APIs with a small working example.
- **Expected Outcome:** Compose header, content, footer, key hints and status badges with plain or branded chrome. Map public palette values to truecolour, 256, 16 and monochrome output. Keep blocked, unknown and failed states distinguishable without colour. Allow an application-defined theme.
- **Validation:** `blood test -k shell_theme` compares both themes at 80×24, 120×40 and 200×60, plus zero and tiny areas. Check empty and non-empty NO_COLOR, TERM=dumb and redirected output against the documented policy.
- **Dependencies:** BASE-002
- Verification mapping: plans/verification/BASE-004.md
- **Files:** `pkg/eddatui/{theme,shell,status}.blood`, theme and shell tests, `examples/status/`, `docs/shell.md`, `workspace.blood`
- **Evidence:** Seven shell tests passed on Linux x86-64 without skips. The branded 80×8 example produced the expected header, three distinct labels and footer with redirected output. No live terminal required.
- **Integration:** [PR #5](https://github.com/eddacraft/eddacraft-tui-blood/pull/5) at `7107d91`.
- **Status:** Complete
