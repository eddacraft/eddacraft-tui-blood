# BASE-004 verification

Plan revision BASE-004.1 follows the foundation contract at 49f23d4 and
[Rust 0.6.0](https://github.com/eddacraft/eddacraft-tui/tree/694ef32d9cdef586d4d8a3bcb242318320c90c07/src)
(`shell.rs`, `mode/mod.rs`, `theme/{eddacraft,depth,traits}.rs` and
`widgets/status_badge.rs`). Author is Codex `/root/shellplan`.
Library maintainers own all obligations.

## Project profile

Use Linux x86-64, Blood 0.0.19, Clang 16+, Python 3.11+ and APS 0.9.0.
Run `blood pkg fetch` before validation. Retain the BASE-001 and BASE-002
checks and all CI gates, including `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `blood test -k package_smoke`,
`blood test -k frame_harness` and `python3 tests/consumer.py`. Record results
by obligation and revision in dev-loop evidence and summarize in the PR.

- **example-test** runs `blood test -k shell_theme` for every obligation.
  Use the actual public renderer and BASE-002 captures at integration scope
  and explicit synthetic environment values at unit scope. Use independent
  expected text and style constants. No host terminal or clock required.
- **static-analysis** complements the tests with Git 2.x
  `git grep -n . -- '*.blood' '*.md'` scoped to the theme, shell, status
  example, tests and documentation. Compare published roles, depth policy,
  API use and example instructions to the pinned reference and tests.
  Include all relevant tracked files without suppressions.

## Obligations

- **SHELL-LAYOUT@1** (inherited, value) — Plain and branded shells reserve
  the top row for the header and the bottom row for footer hints and a
  right-aligned wordmark, leaving the middle rows for content. Use
  integration example-test with the bundled and application-defined themes
  at 80×24, 120×40 and 200×60. Assert the title, mark present only in the
  branded header, content bounds, hint and wordmark positions. Check that
  long hints yield space to the wordmark. Exercise 0×0, 0×3, 3×0, 1×1 and
  3×2 with both themes. Empty areas paint nothing, one row prioritizes the
  header, and two rows leave no content. Check clipping and no overlap.
- **SHELL-PALETTE@1** (inherited, value) — Public palette roles retain
  their RGB values at truecolour and map to documented xterm, ANSI and
  monochrome styles. Use unit example-test on each published role at all
  four depths, plus integration checks on header and badge cells. Pin Ember
  #D95A00 to 166 and bold yellow, the canvas #0D0D0F to 232 and ANSI
  default. Monochrome clears both colours and keeps filled highlights
  reversed. Check an application override changes rendered styles without
  altering the default theme or geometry. Apply static-analysis.
- **SHELL-STATUS@1** (inherited, value) — A working public status screen
  keeps blocked, unknown and failed readable without colour. Apply
  integration example-test to the example's render path and require
  distinct `[ BLOCKED ] Blocked`, `[ ?? ] Unknown` and `[ ERR ] Failed`
  on separate rows at normal sizes. Check blocked is bold on a solid error
  fill, unknown muted and failed bold in the error colour before adaptation.
  At monochrome verify the blocked reverse attribute and all three labels.
  Apply static-analysis to example usage and documented reproduction.
- **SHELL-DEPTH@1** (inherited, value) — The depth resolver honours output
  and environment precedence. Use unit example-test and static-analysis.
  Redirected output, present `NO_COLOR` (empty or non-empty), and explicit
  `TERM=dumb` or empty `TERM` each force monochrome even with truecolour
  advertised. Otherwise exact case-insensitive `COLORTERM=truecolor` or
  `24bit` selects truecolour even if `TERM` is absent. Reject `24bitmap`.
  A remaining `TERM` containing `256color` selects 256, any other identified
  terminal selects 16 and an absent terminal selects monochrome.

Assume the pinned grid width policy and caller-supplied output facts.
These samples cover headless cells and policy resolution. Live terminal
detection and output belong to TERM and platform qualification to QUAL.
Each rejected list is empty. Reusing the frame harness and one focused
suite limits fixture, runtime and review costs. Source comparison checks
policy and documented examples without adding a second renderer.

## Independent design review

Codex reviewers `/root/design_visual` and `/root/design_width` reviewed BASE-004.1. Disposition **PASS**. No discrepancies.
