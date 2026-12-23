# QUAL-003 verification

Codex lead authored this mapping. Library maintainers own the obligations.
Use Blood 0.0.19, Clang 16+, APS 0.9.0 and Python 3.11+ on Linux x86-64.
Set `BLOOD_NO_VERDICT_CACHE=1`. Keep all inherited checks and PR gates,
including `blood pkg fetch`, `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `python3 tests/consumer.py` and
`git diff --exit-code -- package.lock`. Record results by revision in
dev-loop evidence and summarize counts, skips and bounds in the PR.

## Profile and scope

QUAL-003.1 follows the contract at 7107d91. Apply **example-test** and
**observation** from an isolated checkout and **acceptance-review** of
the public instructions and availability matrix by the fresh verifier.
Use Git 2.x, `git clone`, `git checkout --detach REV`, `git rev-parse HEAD`,
the inherited commands and `python3 tests/installation.py REV` with an
explicit immutable full revision. No tag or release.

- **INSTALL-SOURCE@1** (new, operational) — From a clean clone of the
  public origin at the documented integration revision, verify the exact
  checkout, locked manifest, complete package tests, counts and skips.
  Compare library source and manifests to the candidate. Explain any
  documentation-only follow-up. Require the new candidate's clean
  checkout checks too. Use a private temporary working directory with
  no inherited project stores.
- **INSTALL-APP@1** (new, value) — Build an independent sample outside
  the producer tree using only documented steps. Obtain the library
  from that fixed Git revision, verify the revision before use, state
  whether this uses a native Git dependency or a pinned source checkout,
  and exercise the public API with explicit grants. Check successful
  exit, exact plain stdout, empty stderr and no terminal protocol bytes.
  Require repeatability from the recorded lock and no source edits.
- **INSTALL-DOC@1** (new, judgement) — Read `git show HEAD:README.md`,
  licence and attribution files and the published feature matrix.
  Trace setup, capability grants, minimal usage, limits, intentional
  differences and deferred features to sample or test evidence. Inventory
  reused sources and compare the tracked notices and licence texts with
  their pinned originals. Flag unresolved attribution or unsupported
  claims. Keep release and legal sign-off separate.

Assume public Git connectivity, empty project stores and the documented
Linux tools. Rejected lists are empty. One separate consumer exercise and
an independent reading catch missing setup and overstated claims without
publishing a package or creating a tag.

## Independent design review

Codex reviewers `/root/review_kit` and `/root/ops_kit` reviewed QUAL-003.1. Disposition **PASS**. No discrepancies.
