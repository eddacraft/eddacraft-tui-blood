# BASE-003 verification

Plan revision BASE-003.1 uses the foundation contract at 49f23d4 and the
[BASE-001 profile](BASE-001.md). Author is Codex `/root/ci_plan`. The
library maintainers own all three new obligations. Keep PKG-LOCK@1,
PKG-LABEL@1 and PKG-MODE@1 and their checks unchanged.

## Project profile

On clean Linux x86-64, use APS 0.9.0, Blood 0.0.19, Clang 16+ and Python
3.11+. Mandatory local checks are `aps lint --strict && blood check && blood test`,
`blood test -k package_smoke`, `blood --frozen check` and `python3 tests/consumer.py`.
Keep logs by revision in the dev-loop evidence store and link the Actions runs
and skipped platforms in the PR.

- **example-test** runs the mandatory commands from a clean checkout, then
  runs the main check sequence with one deliberately failing Blood assertion
  in a disposable copy. Use actual tools and dependencies without doubles.
- **static-analysis** uses Git 2.x `git show HEAD:<path>` for the README,
  workflow, invoked scripts and dependency pins. Apply the rules below to
  all steps, with no generated workflows or suppressions.
- **observation** uses GitHub CLI 2.x `gh run view <id> --log` and
  `gh run view <id> --json event,headSha,conclusion,jobs` for each sampled
  pull request run. An independent reviewer compares the logs with the
  workflow and source revisions from checkout through completion.

## Obligations

- **CI-LOCAL@1** (error) — Contributors can reproduce the package and plan
  checks from the README. Apply example-test at integration scope and
  static-analysis to the documented commands. Require matching versions,
  verified archive digests, a clean lockfile, successful commands and at
  least one executed Blood test. Assume public download access. Installation
  as an external dependency belongs to QUAL-003.
- **CI-PR@1** (operational) — Pull requests run the same lint, check and
  full test sequence with public inputs, read-only access and visible
  platform omissions. Apply observation to the final candidate run and
  complement with static-analysis of all privilege and input declarations.
  Expect a successful pull_request run, pinned actions and release archives,
  contents read only, no retained checkout credentials, no repository secret
  references, and explicit skipped platform names. Assume a fresh hosted
  Ubuntu x86-64 runner with the standard read-only checkout token. Logs
  cannot prove provider isolation or qualify other targets. Leave native
  platform claims to TERM-003 and QUAL-002.
- **CI-FAIL@1** (operational) — A failing fixture makes the test job fail.
  Apply observation to one disposable PR revision using the same workflow
  and complement with the integration example-test above. Require passing
  setup, lint and check, a named assertion failure, a nonzero Blood test exit
  and failed job conclusion. Compare with the clean green run. Keep the
  negative fixture out of the merged candidate. This samples one assertion,
  assuming identical workflow and toolchain pins. Runner outages and
  cancellations provide no assertion evidence.

The rejected alternatives list is empty for each obligation. Reusing the
documented commands and one disposable fixture limits authoring, runtime,
review and maintenance. The two hosted outcomes cover job behaviour that
the local commands alone cannot establish.

## Review

Independent design reviewers `/root/design_ops` and `/root/design_scope`
reviewed BASE-003.1 against 49f23d4. Disposition **PASS**, no discrepancies.
Run `blood pkg fetch` before checks. Record both the PR revision and the
tested checkout revision. Close the failing probe without merging it.
