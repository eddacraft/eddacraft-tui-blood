# SPEC-001 verification

Plan revision SPEC-001.2 follows the JSON rendering contract at 49f23d4.
Codex `/root/specplan` authored this mapping. Library maintainers own the
obligations inherited from [Rust 0.6.0](https://github.com/eddacraft/eddacraft-tui/tree/694ef32d9cdef586d4d8a3bcb242318320c90c07/src/json_render).

## Project profile

On Linux x86-64 with Blood 0.0.19 and Clang 16+, run `blood pkg fetch` in
a clean checkout. Keep the [BASE-001 checks](BASE-001.md), all project CI
checks, `aps lint --strict` (APS 0.9.0), `blood check` and `blood test`.
Record command output by revision in dev-loop evidence and summarize in the PR.

- **example-test** runs `blood test -k spec_parse` at integration scope through
  the public parser, serializer and validator with no doubles. Use the four
  pinned [fixture files](https://github.com/eddacraft/eddacraft-tui/tree/694ef32d9cdef586d4d8a3bcb242318320c90c07/tests/fixtures/json_render)
  and small synthetic documents. Each obligation below uses this method.
- **static-analysis** complements SPEC-WIRE@1 and SPEC-NAMES@1. Use Git 2.x
  `git ls-files tests/fixtures/json_render` and compare the four checked-in
  JSON files byte for byte with the linked revision. No generated substitutes
  or suppressions. Assume access to the pinned source for this review.

## Obligations

- **SPEC-WIRE@1** (inherited, value) — The flat graph survives a semantic
  round trip. Parse, validate, encode and reparse architecture-health,
  gate-summary and watch-session. Check root `page`, respectively 35, 16
  and 17 elements, title, version, description, types, ordered child IDs and
  prop values. Exercise null, boolean, number, string, array and object
  props, distinguish `props.children` from child IDs and preserve non-null
  visibility. Omitted props and children default to empty, null visibility
  behaves like absence. Object order and whitespace have no significance.
- **SPEC-SHAPE@1** (inherited, error) — Malformed documents fail separately
  from graph validation. Require a location or field diagnostic for broken
  JSON, missing title, version, root, elements or type, wrong container
  types, numeric title, version, root, description or type, and non-string child IDs. A valid graph with missing display props
  or an unresolved data path passes without binding.
- **SPEC-KEYS@1** (inherited, value) — Repeated element IDs and prop keys
  retain only the last value. Check lookup, validation and serialization
  agree, including a superseded unknown component. Reject duplicate
  known schema fields with field diagnostics, testing repeated root and type separately.
- **SPEC-NAMES@1** (inherited, error) — The base catalogue matches the 12
  distinct case-sensitive names in `catalog-names.json`. Check both set
  differences are empty and reject a case variant with its ID and type.
- **SPEC-GRAPH@1** (inherited, error) — Validation reports structural faults
  across all elements and accepts shared children. Check a missing root ID,
  dangling parent-child pair and unknown component together. Expect a closed
  ID path for self, mutual and disconnected cycles. Accept a diamond, a
  repeated child and a 50,000-element acyclic chain as in the pinned Rust test.
- **SPEC-FAN@1** (inherited, error) — A Stack accepts 512 child IDs and at
  513 parses but fails validation with element ID, count and limit. Count
  repeated references. A Text element with 513 references avoids this
  layout diagnostic. Grid clipping belongs to the layout stage.

All rejected lists are empty. Reusing the public fixtures and one focused
suite keeps authoring, runtime, review and maintenance small. Source comparison
checks provenance independently of the parser. These samples assume input
within Blood's JSON limits. Binding, sanitization and render budgets belong to
SPEC-002, custom registration to SPEC-003 and layout to SPEC-004.

## Independent design review

Codex reviewers `/root/bounds` and `/root/contracts` reviewed SPEC-001.2. Disposition **PASS**. Revision 2 resolves missing scalar diagnostics, duplicate field checks and the long-chain sample size.
