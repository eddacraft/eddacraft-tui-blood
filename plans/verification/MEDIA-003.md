# MEDIA-003 verification

Codex lead authored this mapping. Library maintainers own the obligations.
Use Blood 0.0.19, Clang 16+, APS 0.9.0 and Python 3.11+ on Linux x86-64.
Set `BLOOD_NO_VERDICT_CACHE=1`. Keep all inherited checks and PR gates,
including `blood pkg fetch`, `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `python3 tests/consumer.py` and
`git diff --exit-code -- package.lock`. Record results by revision in
dev-loop evidence and summarize counts, skips and bounds in the PR.

## Profile and scope

MEDIA-003.2 is conditional on the MEDIA-002 direct WezTerm evidence
and the integrated KIT-001 overlays. Limit support to one opt-in
Kitty-protocol placement on that direct Linux emulator. Retain
image_fallback, form_focus, session and frame tests. Use **example-test**
through `blood test -k image_transport` with public APIs and an observable
sink and **static-analysis** via Git 2.x
`git grep -n . -- 'pkg/eddatui/*.blood' 'examples/**/*.blood'`
to inspect every path for clipping, arithmetic, effects and failure
handling. Use **observation** on the real Blood output and live emulator
for the last obligation.

- **IMAGE-SELECT@1** (new, state) — Require opt-in, direct identified
  target and a matching positive Kitty query result. Reuse the result
  across frames, never probe per frame. Check default off, redirection,
  multiplexer, unknown terminal, timeout, malformed input, wrong ID,
  error response and a later session. No unqualified transport writes.
  Preserve unrelated input for the caller.
- **IMAGE-WIRE@1** (new, value) — Check exact query, placement and
  ID-specific deletion bytes against independent fixtures, including
  payload reconstruction across the chunk boundary. Test maximum
  accepted dimensions and pixel budget, oversized and short data.
  No invalid indexing or large allocation before rejection. Compare
  original, unchanged, moved and resized output with expected positions,
  cursor and obsolete placement removal. A partial clip or intersecting
  overlay must leave no graphics outside the visible region. Check
  fallback cells, including sentinels and restoration after uncovering.
- **IMAGE-RECOVER@2** (new, error) — Inject rejected writes during
  query, placement, replacement and cleanup. Check failed delivery at message
  boundaries and interrupted output inside an escape sequence. Retain
  pending cleanup, cancel an incomplete sequence before new output and
  remove a possibly delivered placement when the channel recovers.
  Check next-frame cells, no new placements after failure and idempotent
  close. Report permanently unavailable sinks honestly.
- **IMAGE-DISPLAY@2** (new, operational) — Use the generated checkerboard
  with the Blood encoder in direct WezTerm. Record native platform and
  emulator version, matching reply, original and new coordinates and
  observed pixels before and after placement, cover, repaint, resize,
  removal and exit. Compare with the MEDIA-002 method on a private
  display. Also have the sink forward an incomplete query APC and,
  separately, an interrupted placement APC before reporting a failure.
  Let Blood recover and send a distinct fallback frame followed by more
  text. Compare visible fallback, adjacent sentinels and following text
  with a clean reference, checking that no stale image remains. Require
  clean final screen and restored modes in each case. Withhold
  support for any unobserved path.

Assume a single session owner and a serial sink that reports acceptance
or failure. The rejected lists are empty. One qualified protocol plus
negative route tests avoids treating decoder support as display evidence.

## Independent design review

Codex reviewers `/root/graphics_contract` and `/root/graphics_recovery` reviewed MEDIA-003.2. Disposition **PASS**. Revision 2 adds interrupted query writes and requires visible fallback, surrounding cells and subsequent text on the emulator after interrupted query and placement writes.
