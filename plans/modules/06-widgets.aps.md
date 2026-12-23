# Input, data and feedback widgets

| ID | Priority | Status |
| --- | --- | --- |
| KIT | medium | Complete |

**Last reviewed:** 2026-12-23

## Purpose

Turn Blood's built-in controls into reusable components with consistent focus, theme and sizing behaviour.

## In Scope

Forms, data navigation, overlays, notifications and animated feedback.

## Work Items

### KIT-001: Compose forms and focusable overlays

- **Intent:** Make controls usable with the keyboard alone.
- **Expected Outcome:** Compose containers, dividers, select, confirm, text input, modal dialogs and a searchable command palette. Generate help from active bindings. Hidden and disabled controls skip focus. Closing a nested overlay restores the previous focus.
- **Validation:** `blood test -k form_focus` steps through entry, paste, Tab, reverse Tab, confirm, cancel and resize. Check padding, disabled actions, background input suppression and focus restoration.
- **Dependencies:** QUAL-001
- Verification mapping: plans/verification/KIT-001.md
- **Files:** pkg/eddatui/{form*,overlay*,palette}.blood, examples/widgets, docs/forms.md
- **Evidence:** Replay form_focus and the [public widget consumer](../../examples/widgets/main.blood) for focus, help, input, clipping and two overlay levels. See [forms](../../docs/forms.md).
- **Integration:** [PR #13](https://github.com/eddacraft/eddacraft-tui-blood/pull/13) at `61c5992`.
- **Status:** Complete

### KIT-002: Edit text with read-only context

- **Intent:** Allow focused edits inside a larger document.
- **Expected Outcome:** Preserve original line endings and surrounding read-only lines. Support dirty and saved states, cursor visibility, paging and line numbers. Keep file access optional and surface save failures without discarding edits.
- **Validation:** `blood test -k editor_context` covers mixed line endings, multibyte edits, selections at protected boundaries, a failed save and a byte-for-byte no-edit round trip.
- **Dependencies:** KIT-001
- Verification mapping: plans/verification/KIT-002.md
- **Files:** pkg/eddatui/editor*.blood, docs/editor.md
- **Evidence:** Run editor_context for byte preservation, guarded ranges, paging, wide cursors and typed failure with identical retry bytes. [Save callbacks](../../docs/editor.md) delegate storage to the caller.
- **Integration:** [PR #15](https://github.com/eddacraft/eddacraft-tui-blood/pull/15) at `38fdd15`.
- **Status:** Complete

### KIT-003: Navigate tables, trees and live logs

- **Intent:** Keep large collections usable as rows change.
- **Expected Outcome:** Provide sortable tables, expandable trees with stable identities and a filterable, searchable log panel. Retain explicit tail-follow intent and selection across insertions. Bound visible-row rendering and avoid recursive traversal of deeply nested trees.
- **Validation:** `blood test -k data_navigation` checks sorting, collapse, removal, next/previous search, append while scrolled away and return to tail. Count rendered rows in a 10,000-row fixture and exercise a deep chain.
- **Dependencies:** QUAL-001
- Verification mapping: plans/verification/KIT-003.md
- **Files:** pkg/eddatui/{navigation,nav_tests,tree,table,log}.blood, examples/widgets, docs/navigation.md
- **Evidence:** Run data_navigation with three 10,000-row cases and a fully expanded chain 10,000 nodes deep. See [navigation](../../docs/navigation.md) and the [consumer](../../examples/widgets/main.blood) for public construction.
- **Integration:** [PR #13](https://github.com/eddacraft/eddacraft-tui-blood/pull/13) at `61c5992`.
- **Status:** Complete

### KIT-004: Stack measured notifications

- **Intent:** Keep multiline notifications readable without obscuring higher overlays.
- **Expected Outcome:** Support severity, custom icons, wrapping, placement, gaps and a visible count limit. Measure the same grapheme widths used for painting. Clip oversized content to the available area.
- **Validation:** `blood test -k toast_stack` checks stacked heights, wide icons, joined emoji, narrow areas and overlay order before and after resize.
- **Dependencies:** KIT-001
- Verification mapping: plans/verification/KIT-004.md
- **Files:** pkg/eddatui/{toast*,overlay}.blood, docs/toasts.md
- **Evidence:** Run toast_stack and form_focus for measured wrapping, six anchors, dismissal and a modal above [notifications](../../docs/toasts.md).
- **Integration:** [PR #15](https://github.com/eddacraft/eddacraft-tui-blood/pull/15) at `38fdd15`.
- **Status:** Complete

### KIT-005: Animate progress without extra state updates

- **Intent:** Show activity and determinate progress for one task or many.
- **Expected Outcome:** Provide spinner presets, progress bars, per-task outcomes and an aggregate view. Define elapsed time and ETA for known totals, preserve unknown totals and settle animations at the final value. Stop scheduled redraws when idle.
- **Validation:** `blood test -k progress_clock` steps a fixed clock through start, retarget, interruption and completion. Check the reference 250 ms easing, repeated draws at one instant, unknown totals, zero work and the final idle frame.
- **Dependencies:** QUAL-001
- Verification mapping: plans/verification/KIT-005.md
- **Files:** pkg/eddatui/{progress*,spinner}.blood, docs/progress.md
- **Evidence:** Use progress_clock to inspect [nine fixed-clock checks](../../pkg/eddatui/progress_tests.blood), including equal weighting, an unknown total, retargeting during the 250 ms ease and idle cancellation.
- **Integration:** [PR #14](https://github.com/eddacraft/eddacraft-tui-blood/pull/14) at `448abcb`.
- **Status:** Complete
