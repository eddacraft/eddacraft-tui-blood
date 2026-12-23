# SPEC-002 verification

Codex lead authored this mapping. Library maintainers own the obligations.
Use Blood 0.0.19, Clang 16+, APS 0.9.0 and Python 3.11+ on Linux x86-64.
Set `BLOOD_NO_VERDICT_CACHE=1`. Keep all inherited checks and PR gates,
including `blood pkg fetch`, `aps lint --strict`, `blood check`,
`blood --frozen check`, `blood test`, `python3 tests/consumer.py` and
`git diff --exit-code -- package.lock`. Record results by revision in
dev-loop evidence and summarize counts, skips and bounds in the PR.

## Profile and scope

SPEC-002.2 follows the JSON contract at 8aaaf69, Rust 694ef32
`src/json_render/{binding,sanitize,renderer}.rs` and the SPEC-001 mapping.
Keep `blood test -k spec_parse`. Use **example-test** via
`blood test -k spec_bounds` for each obligation. Use synthetic JSON and a
recording component to observe the real pre-layout and paint boundaries.
Complement with **static-analysis** via Git 2.x
`git grep -n . -- 'pkg/eddatui/spec*.blood'` on all binding and traversal
paths for bypasses, unbounded copying before truncation, counter resets and
unsafe arithmetic. Include every helper without suppressions.

## Obligations

- **BIND-PATH@1** (inherited, value) — At unit scope only a singleton
  string-valued `$data` object binds. Check dotted keys, array indexes,
  empty path (whole context), repeated dots, wrong types, out-of-range
  indexes, null and missing data. Missing resolves to null, displayed as
  an em dash. Require nested arrays and objects, literal sibling fields,
  non-string references and immutable original inputs. Values supplied
  by the data context are not reinterpreted as references.
- **BIND-SAFE@1** (inherited, value) — At integration scope ensure all
  layout and paint callbacks see sanitized nested keys and strings,
  including literal and bound data, and no unsafe fallback label reaches
  the grid. Exercise C0, C1, DEL, bidi and zero-width formatting controls,
  printable Unicode and collisions after key cleaning and
  truncation. The first stored value wins at both callbacks. Check a clean
  key followed by the same key containing BEL and two keys with identical
  prefixes of the full area budget, requiring the first key/value only. Check deterministic
  degradation for invalid props and missing elements. Inspect every path.
- **BIND-LIMIT@1** (inherited, value) — Before component use limit each
  array or object to 1,000 entries and each key and string to a prefix of
  max(1,024, 4 × area cells) Unicode scalars including removed characters.
  Permit one extra scalar for detecting truncation.
  Check 999, 1,000, 1,001 entries at outer and nested levels and exact
  and one-over string budgets for small and large areas. Verify both
  callback boundaries and inspect clipping before expensive work.
- **BIND-WALK@1** (inherited, state) — Without prior validation stop at
  depth 64 (root zero) and at most 4,096 visits including the terminal
  budget marker. At integration scope require all callbacks through depth 63,
  a depth marker without a callback at depth 64,
  zero visits for empty areas, bounded self-cycle and long chain, and one
  budget marker for a shallow shared DAG exceeding the limit. Require
  legitimate repeated children to render twice, per-draw budget reset and
  deterministic repeat output. Inspect counters and early exits.

Assume already parsed values within the pinned JSON parser's limits.
The rejected lists are empty. Recording the exact callback arguments
covers both stages with one fixture, and source review distinguishes
up-front bounds from truncation after unbounded work. Custom registration
belongs to SPEC-003 and catalogue-specific fallbacks to SPEC-004.

## Independent design review

Codex reviewers `/root/downstream` and `/root/api_bounds` reviewed SPEC-002.2. Disposition **PASS**. Revision 2 resolves collision order, string scan bounds and the depth marker.
