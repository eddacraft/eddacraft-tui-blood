# TERM-005 verification

Codex lead authored this mapping. Library maintainers own the obligations.
Use Blood 0.0.19, Clang 16+, APS 0.9.0 and Python 3.11+ on Linux x86-64.
Set `BLOOD_NO_VERDICT_CACHE=1`. Keep all inherited checks and PR gates,
including `blood pkg fetch`, `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `python3 tests/consumer.py` and
`git diff --exit-code -- package.lock`. Record results by revision in
dev-loop evidence and summarize counts, skips and bounds in the PR.

## Profile and scope

TERM-005.3 follows 8aaaf69, the TERM-001 session checks and Rust 694ef32
`src/osc7501.rs`. Apply **example-test** via `blood test -k program_status`
for every obligation. Use literal wire oracles, synthetic input chunks,
an explicit clock and a recording output sink. Complement with
**static-analysis** via Git 2.x `git grep -n . -- 'pkg/eddatui/*.blood'`
on protocol code for bounded storage, no terminal reads and no host effects,
without exclusions.

- **OSC-WIRE@1** (inherited, value) — Check byte-exact query, clear,
  idle, working, blocked, done and error frames at unit scope. Assert
  supported and unsupported states and kinds, blocked falling back to
  working and unsupported done or error clearing. Unknown progress omits
  the field, zero is explicit and values above 100 clamp.
- **OSC-LIMIT@1** (inherited, value) — Unit cases accept ASCII tokens
  of 1 and 64 bytes using letters, digits and `._/-`, reject empty,
  65-byte, control, colon and non-ASCII tokens. Verify title and message
  sanitisation including C0, C1 and bidi controls, known padded Base64
  examples and multibyte boundaries. Cap cleaned text at 128 bytes per
  field and the entire frame at 511 including ST, fitting title first.
  Inspect buffer growth and transport independence.
- **OSC-REPLY@2** (inherited, state) — Unit cases feed ST and BEL replies
  whole and fragmented including a split introducer and terminator.
  Retain just working, done and error from working,done,error,paused.
  Reject malformed controls and malformed lists. Missing working cannot
  negotiate. Accept a well-formed 1,024-byte reply and reject at byte
  1,025. Require bounded accumulation and no status on timeout.
- **OSC-IO@2** (new, state) — Integrate with a caller-owned stream.
  Check unrelated keys before, between complete messages and after a
  reply survive in order, including trailing bytes in the same read.
  Check prefix mismatches, partial-input timeout and late replies.
  Redirected output emits zero query, status or clear bytes. Inspect the
  routing boundary for independent reads.
  On opt-in, negotiate capability, send an active status and exit
  through the caller. Assert exactly one matching final clear and no
  subsequent status. Unknown capability and timeout preserve ordinary
  text. Disabled sessions emit no query, status or clear.

Assume UTF-8 text and an explicit negotiated session. These wire probes
cannot establish emulator support. Rejected lists are empty. A pure codec
with deterministic chunks and a recording sink covers byte-level behaviour
without introducing emulator dependencies. QUAL owns live evidence.

## Independent design review

Codex reviewers `/root/design_apps` and `/root/contract_apps` reviewed TERM-005.3. Disposition **PASS**. Revision 2 added caller exit and timeout checks. Revision 3 clarifies forward compatibility and reply limits.
