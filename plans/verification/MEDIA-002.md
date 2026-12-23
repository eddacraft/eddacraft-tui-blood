# MEDIA-002 verification

Codex lead authored this mapping. Library maintainers own the obligations.
Use Blood 0.0.19, Clang 16+, APS 0.9.0 and Python 3.11+ on Linux x86-64.
Set `BLOOD_NO_VERDICT_CACHE=1`. Keep all inherited checks and PR gates,
including `blood pkg fetch`, `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `python3 tests/consumer.py` and
`git diff --exit-code -- package.lock`. Record results by revision in
dev-loop evidence and summarize counts, skips and bounds in the PR.

## Profile and scope

MEDIA-002.1 follows the contract at 7107d91. Use **example-test** via
`blood test -k image_fallback` at unit and integration scope and
**static-analysis** via Git 2.x `git grep -n . -- 'pkg/eddatui/*.blood'`
for size checks, transport choice and terminal effects without exclusions.
Use **acceptance-review** by the independent verifier via
`git show HEAD:docs/images.md` to judge the protocol matrix.

- **IMAGE-CELL@1** (new, value) — A generated checkerboard becomes
  exact upper-half blocks with expected alternating foreground and
  background colours on the real grid. Test even and odd heights,
  nonzero origin, clipping, zero-sized and one-cell areas, and unchanged
  adjacent sentinels. Exercise each configured dimension and pixel budget
  at its boundary and one beyond. Enormous dimensions and short buffers
  must fail before a large allocation, unchecked indexing or overflow.
- **IMAGE-FALLBACK@1** (new, state) — Use synthetic caller facts and
  captured output to check redirected text, colour, no reply, explicit
  disable, unavailable protocol and unknown multiplexer. Verify that
  transitions between sizes leave no stale pixels in the owned region.
  Require no graphics escapes in the fallback. Inspect the actual route.
- **IMAGE-PROOF@1** (new, judgement) — For each of Kitty, Sixel and
  iTerm2 separately assess the pinned toolkit's outbound facilities,
  detection, direct and multiplexed use, placement, covering, repaint,
  resize and removal. Cite inspected sources and version. Record
  unsupported and untested outcomes separately. Require **observation**
  for any success, using the checkerboard on a named terminal and version,
  OS, multiplexer and version if present, with recorded positions and
  before and after display observations over that sequence including
  exit. Without this evidence do not claim support or promote MEDIA-003.

Assume synthetic RGB input and a headless grid. No physical terminal
is assumed available. Rejected lists are empty. Tiny fixtures plus source
review cover the fallback cheaply. Decoder tests cannot establish display.

## Independent design review

Codex reviewers `/root/review_kit` and `/root/ops_kit` reviewed MEDIA-002.1. Disposition **PASS**. No discrepancies.
