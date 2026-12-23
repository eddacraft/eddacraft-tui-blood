# Pretext streaming layout

| ID | Priority | Status |
| --- | --- | --- |
| TEXT | high | Complete |

**Last reviewed:** 2026-12-23

## Purpose

Keep styled text stable while words arrive in fragments and the space around them changes.

## In Scope

Incremental measurement, line layout, exclusion zones, caching and a reproducible streaming example.

## Work Items

### TEXT-001: Measure and stitch styled chunks

- **Intent:** Reuse measured text when more content arrives.
- **Expected Outcome:** Separate prepared text from line layout. Carry incomplete word, grapheme and CRLF boundaries across appends, including empty chunks and style changes. Match the renderer's width policy and invalidate measurements if that policy changes.
- **Validation:** `blood test -k prepared_text` compares one-shot and chunked input at every valid split for spaces, split CRLF, combining marks, CJK, flags, emoji modifiers and joined emoji. Counters show that completed prefixes stay measured.
- **Dependencies:** BASE-002
- Verification mapping: plans/verification/TEXT-001.md
- **Files:** `pkg/eddatui/prepared*.blood`, `docs/prepared.md`, manifests and lock
- **Evidence:** Eight tests passed with 41 split pairs and 32 grid comparisons. Appends after 1 and 256 words both needed two width queries. This excludes segmentation and allocation.
- **Integration:** [PR #6](https://github.com/eddacraft/eddacraft-tui-blood/pull/6) at `eaf6d08`.
- **Status:** Complete

### TEXT-002: Lay out text around moving shapes

- **Intent:** Reflow a measured paragraph around a chart or sidebar without drawing into reserved cells.
- **Expected Outcome:** Implement rectangular and circular exclusions, row bands, positioned styled runs, clipping and explicit overflow. Retain the layout across identical draws. Invalidate it on content, width, exclusion or measurement-policy changes.
- **Validation:** `blood test -k pretext_layout` checks repeated frames, resize, overlapping exclusions, fully covered rows, long words and shrinking content. No stale cells, broken clusters or writes inside exclusions remain.
- **Dependencies:** TEXT-001
- Verification mapping: plans/verification/TEXT-002.md
- **Files:** `pkg/eddatui/{exclusion,layout,layout_tests,pretext}.blood`, [layout guide](../../docs/layout.md)
- **Evidence:** Thirteen layout tests cover first-gap wrapping, exclusions, clipping, cached and fresh comparisons, read-only draws, wide glyph boundaries and overflow. Streaming cost remains with TEXT-003.
- **Integration:** [PR #8](https://github.com/eddacraft/eddacraft-tui-blood/pull/8) at `897c4f3`.
- **Status:** Complete

### TEXT-003: Replay a streaming dashboard workload

- **Intent:** Measure the benefit and cost of caching on a real screen.
- **Expected Outcome:** A self-contained example replays a synthetic feed alongside a moving panel. Provide a headless replay with fixed time, chunk schedule, dimensions and resize events. Report measurement counts, layout passes, memory and frame-time distribution for cold, warm and append frames.
- **Validation:** `blood test -k streaming_replay` compares cached frames with fresh layout on the same trace. Reproduce the benchmark from documented commands and report toolchain, hardware and workload. Only compare implementations on matched inputs.
- **Dependencies:** TEXT-002, BASE-004, TERM-002
- Verification mapping: plans/verification/TEXT-003.md
- **Files:** `examples/stream/`, `tests/observe_stream.py`, [streaming results](../../docs/stream.md)
- **Evidence:** Three replay tests and 180 matched frame pairs, 30 samples per mode and frame class. Unchanged draws required zero measurements or layout passes. Appending took 37 width queries versus 82 fresh. The observer reports combined process peak RSS.
- **Integration:** [PR #10](https://github.com/eddacraft/eddacraft-tui-blood/pull/10) at `a66dc67`.
- **Status:** Complete
