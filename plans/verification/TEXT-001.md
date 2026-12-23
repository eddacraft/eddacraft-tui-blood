# TEXT-001 verification

Plan revision TEXT-001.2 follows the streaming contract at 49f23d4.
Author is Codex `/root/textplan`. The library maintainers own each obligation.
The [Rust preparation reference](https://github.com/eddacraft/eddacraft-tui/blob/694ef32d9cdef586d4d8a3bcb242318320c90c07/src/pretext/prepare.rs)
defines word, break and style behaviour. Blood's renderer determines cell widths.

## Project profile

Use Linux x86-64, Blood 0.0.19, Clang 16+, Python 3.11+ and APS 0.9.0.
From a clean checkout run `blood pkg fetch`. Keep `aps lint --strict`,
`blood check`, `blood --frozen check`, `blood test`, `blood test -k package_smoke`,
`blood test -k frame_harness`, `python3 tests/consumer.py` and all CI checks.
Record results by revision in dev-loop evidence and summarize skips in the PR.

- **exhaustive-check** runs `blood test -k prepared_text` at unit scope
  on the finite split domain below. Require all 41 input pairs to execute.
- **example-test** uses the same command for the named unit cases and
  integration with a real in-memory terminal grid. No mocks or live TTY.
- **static-analysis** uses Git 2.x `git grep -n . -- 'pkg/eddatui/*.blood'`.
  Inspect all preparation sources for uncounted width calls or rescans
  of completed prefixes, without suppressions or generated exclusions.

## Obligations

- **TEXT-SPLIT@1** (new, value) — Chunk boundaries preserve the prepared
  text, word boundaries, grapheme spans, cell widths, soft space widths
  and hard breaks. Apply exhaustive-check under Unicode width with one
  style, comparing one-shot input to prefix, empty chunk, suffix at each
  listed UTF-8 byte offset. Exclude instrumentation counters from equality.
  The domain covers each scalar boundary including both ends, because
  exactly those offsets split valid strings into two valid UTF-8 strings.
  This completeness argument is limited to TEXT-SPLIT@1 and these samples.

  | Input | Byte offsets, inclusive |
  | --- | --- |
  | ` hello  world ` | 0 through 14 |
  | `a\r\nb` | 0 through 4 |
  | `e\u{0301}x` | 0, 1, 3, 4 |
  | `A界B` | 0, 1, 4, 5 |
  | `🇦🇺x` | 0, 4, 8, 9 |
  | `👍🏽x` | 0, 4, 8, 9 |
  | `👩‍💻x` | 0, 4, 7, 11, 12 |

- **TEXT-RUNS@1** (inherited, state) — Appends preserve mid-word style
  changes and distinguish spaces from forced breaks. Apply unit example-test
  to red `hel` followed by blue `lo` and same-style `!`. Require one word,
  width six and two style runs. A style change between `e` and U+0301 must
  preserve the style boundary without double-counting or splitting the
  measured grapheme. Require one break after CR, still one after an empty
  chunk and LF, and two for successive independent breaks. Check leading,
  repeated and trailing spaces separately from breaks.
- **TEXT-WIDTH@1** (new, value) — Preparation follows the active renderer
  policy and invalidates cached widths on policy changes. Use integration
  example-test to compare the six non-break samples above with the column
  advance of `terminal.put_str` at column zero on a fresh 32-column grid
  for each `grid.width_method` (Unicode, UnicodeWide, NoZwj, Wcwidth).
  Include U+261D U+1F3FB and U+2764 U+FE0F as extra grid-only cases
  to distinguish the four policies. In Unicode, independently require
  a single leading cluster with byte span [0,8) for each flag and modified
  emoji in the split table, [0,11) for the joined emoji and [0,3) for the
  combining sequence. Check the following x separately. Do not assume
  identical segmentation under NoZwj or Wcwidth.
  Switch `👩‍💻 x` from Unicode to Wcwidth and back. Check the completed
  first word’s width and the open tail against fresh measurements,

  require a changed total width and then restoration, and compare each state to
  fresh preparation. Assume the pinned toolkit's policies.
- **TEXT-REUSE@1** (inherited, state) — Appending under the same policy
  leaves completed prefixes measured independently of line layout.
  Apply unit example-test complemented by static-analysis. Compare deltas in actual
  measurement counters for identical open tails after short and long
  space-terminated prefixes. Require equal positive work for a non-empty
  suffix, none for empty input, unchanged completed words and new work
  when switching policy. Allow revisiting the unfinished tail.

Each rejected list is empty. The small split table is cheap to review and
rerun. Fixed cluster expectations complement the grid’s aggregate width checks. Source inspection ties counters
to actual work. Arbitrary multi-chunk schedules, full Unicode coverage and
physical terminals remain outside these samples. TEXT-002 owns wrapping
and clipping, TEXT-003 owns replay costs and QUAL-002 owns platform testing.

## Independent design review

Codex reviewers `/root/design_width` and `/root/design_visual` reviewed TEXT-001.2. Disposition **PASS**. Revision 2 adds cluster spans, distinguishes four width policies and tests completed prefixes under policy changes.
