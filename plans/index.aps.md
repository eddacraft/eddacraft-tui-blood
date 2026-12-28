# eddacraft-tui-blood roadmap

## Overview

The [status screen](../examples/status) renders through the public Blood
API. The [frame harness](../docs/frames.md) compares styled cells, cursor
and focus. The [dashboard parser](../docs/spec.md) checks component graphs.

This port runs alongside the Rust [eddacraft-tui](https://github.com/eddacraft/eddacraft-tui)
while Blood matures. New work follows Blood releases and changes in the Rust
library. The gaps in the parity matrix are a record, not a backlog.

## Problem & Success Criteria

A small demo can draw a convincing screen while hiding failures in streaming
text, resizing or terminal recovery. We will use these checks to judge the port.

- [x] A separate Blood application renders the example through the public API.
- [x] Replaying the same input and clock trace yields the same styled cells and focus.
- [x] Streaming text, a data-bound dashboard and a graph probe have reproducible results.
- [x] Every claimed interactive platform has native input and teardown evidence.
- [x] A [clean installation](../docs/installation.md) reproduces the documented examples and limitations.

## Modules

| Module | ID | Main question |
| --- | --- | --- |
| [Foundation](modules/01-foundation.aps.md) | BASE | Can a contributor build, test and theme a screen? |
| [Terminal sessions](modules/02-terminal.aps.md) | TERM | Do input, background work and cleanup coexist? |
| [Pretext](modules/03-pretext.aps.md) | TEXT | Can a growing paragraph reuse measurements as its surroundings move? |
| [JSON rendering](modules/04-json-render.aps.md) | SPEC | Can a consumer add a renderer and supply changing data? |
| [Flow graphs](modules/05-flow.aps.md) | FLOW | Can graph geometry become readable, interactive terminal cells? |
| [Widgets](modules/06-widgets.aps.md) | KIT | Do controls compose and retain focus and selection? |
| [Optional media](modules/07-media.aps.md) | MEDIA | Which terminals can display and remove images reliably? |
| [Qualification](modules/08-qualification.aps.md) | QUAL | What can a user install and expect to work? |
| [Rust comparison](modules/09-parity.aps.md) | PAR | How far can consumers take the same workloads on Blood? |

## Milestones

1. **First screen.** Build the package, example, frame harness and contribution checks.
2. **Feasibility review.** Exercise terminal recovery, streaming layout, a custom
   dashboard and graph geometry. Record the evidence and recommendation in QUAL-001.
3. **Component coverage.** Extend the catalogue and widgets. Promote the graph
   and image tasks from Draft only after their respective probes support a design.
   Optional features can be deferred independently.
4. **Candidate rehearsal.** Check target support, measure performance and install
   from a fixed Git revision. A release requires a separate decision.

## Feature parity matrix

The behavioural reference is the public
[Rust 0.6.0 source snapshot](https://github.com/eddacraft/eddacraft-tui/tree/694ef32d9cdef586d4d8a3bcb242318320c90c07).
Blood APIs can differ. Track observable behaviour in this library, even when
the underlying toolkit already provides a primitive.

| Capability | APS items | Current parity |
| --- | --- | --- |
| Styled snapshots and headless tests | BASE-002, PAR-001 | [Partial](../docs/frames.md). Owned cells, focus, cursor and timed events. Two Rust crops checked. [Whole dashboard glyphs](../docs/dashboard.md) differ at both sizes. |
| Theme overrides, colour depth, shell and status badges | BASE-004, PAR-004 | [Partial](../docs/theme.md). Eight badge meanings, semantic styles and unbranded output at four colour depths. Full Rust theme parity unverified. |
| Terminal detection, session lifecycle and recovery | TERM-001, TERM-003, PAR-004, PAR-005 | [Partial](../tests/terminal_session.py). Scoped [host reuse](../docs/session.md), Linux PTY and [WezTerm controls](../docs/windows.md#linux-emulator-control) tested. [Windows selects plain output](../docs/windows.md). [macOS ARM64 PTYs and linked applications](../docs/qualification.md) checked. Physical consoles unverified. |
| Screen navigation, keyboard, paste, mouse and wake handling | TERM-002 | [Partial](../docs/events.md). Headless routing and private Linux wake and close tests. [Linux WezTerm key, resize and wake](../docs/console.md) observed on a virtual display. Physical consoles untested. |
| Optional CLI runner and plain output | TERM-004 | [Partial](../docs/runner.md). Global options, dispatch and piped streams tested. Live console entry unverified. |
| OSC 7501 program status | TERM-005 | [Partial](../pkg/eddatui/program_status_tests.blood). Caller-routed negotiation, limits and cleanup tested. Emulator support unverified. |
| Streaming text, cached layout and exclusions | TEXT-001, TEXT-002, TEXT-003 | [Partial](../pkg/eddatui/prepared_tests.blood). Styled chunks and [cached exclusion layout](../pkg/eddatui/layout_tests.blood) tested. [Streaming replay](../docs/stream.md) compares six frame classes. General Rust layout equivalence unverified. |
| JSON graph validation, binding and sanitisation | SPEC-001, SPEC-002 | [Partial](../pkg/eddatui/spec_tests.blood). Three templates validated. [Binding tests](../pkg/eddatui/spec_walk_tests.blood) cover sanitisation and traversal limits. See the [catalogue](../docs/catalogue.md) for layout coverage. |
| Custom components, responsive catalogue and charts | SPEC-003, SPEC-004, PAR-001 | [Partial](../examples/weather/weather_tests.blood). External renderer and [responsive components and charts](../docs/catalogue.md). HeatMap is a placeholder. Exact Rust styling unverified. |
| Graph layout, selection, viewport and graph changes | FLOW-001, FLOW-002, FLOW-003, PAR-003 | [Partial](../docs/graph.md). Cell layout, fit, zoom, pan, selection and dragging. [History and rebuilds](../docs/history.md) use bounded graphs. [250 nodes](../pkg/eddatui/graph_scale_tests.blood) tested. Long edges can still exceed the layout budget. |
| Forms, wrappers, modals and overlays | KIT-001, PAR-004 | [Partial](../docs/forms.md). Control visibility, disabled states, focus, modals and palettes on the headless grid. Generic [padding, visibility and dimming](../docs/wrappers.md). Live input unverified. |
| Multiline editor and protected context | KIT-002 | [Partial](../docs/editor.md). Protected edits, line endings and save outcomes. Live editing unverified. |
| Data tables, trees and searchable logs | KIT-003 | [Partial](../docs/navigation.md). Stable selections, search and bounded painting on 10,000 rows. Live scrolling unverified. |
| Toasts and stacked notifications | KIT-004 | [Partial](../docs/toasts.md). Wrapped, clipped notifications with overlay ordering. Live display unverified. |
| Spinners, animations and parallel progress | KIT-005 | [Partial](../docs/progress.md). Fixed-clock tests for progress and animation. Live timing unverified. |
| Large text banners | MEDIA-001 | [Partial](../docs/banner.md). Two block sizes and plain fallback. Limited glyph repertoire. |
| Image fallback and terminal graphics | MEDIA-002, MEDIA-003 | [Partial](../docs/images.md). Text and half blocks. [Opt-in Kitty graphics](../docs/image-display.md) on direct WezTerm only. No Sixel, iTerm2 or multiplexer transport. |

[Matched Linux traces](../docs/compare.md) cover streaming, scrolling and
overlays (PAR-002). See the differences in layout and emitted bytes before
comparing timings.

Update the row with the implementation. Link a test or reproducible example
for **Equivalent** or **Partial**, and name any remaining gap. Explain
**Intentionally different** behaviour and identify **Blood-only** additions.
Keep unimplemented features **Missing**. A successful probe alone leaves the
feature unimplemented.

## Integration evidence

[Review the merged revisions, test counts and workflow runs](verification/integration.md)
for the original 30 items and five comparison items. The parity matrix
still identifies gaps. Publishing a release requires a separate decision.

## Working with the plan

Read the Markdown directly or use [APS](https://github.com/eddacraft/anvil-plan-spec)
0.9.0 from the repository root.

```sh
aps lint --strict
aps next --strict
aps graph
```

Ready describes the scope of an item. Its dependencies must also be complete
before work starts. Record the test results, skipped cases and evidence when
completing an item. Keep all examples reproducible with public or generated
inputs. Use synthetic events, paths, data and terminal transcripts.

## Technical references

The initial assessment used [Blood v0.0.19](https://github.com/anomalyco/blood/releases/tag/v0.0.19).
Recheck these interfaces when choosing the toolchain in BASE-001.

- [TUI interface](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/tui/INTERFACE.md)
  and [headless test driver](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/tui/harness.blood)
- [Render and input loop](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/tui/engine/settle.blood)
  and [terminal wake channel](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/terminal/wake.blood)
- [Text width policies](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/ui/tokens/text.blood)
  and [ownership and closure rules](https://github.com/anomalyco/blood/blob/v0.0.19/docs/guide/ownership.md)
