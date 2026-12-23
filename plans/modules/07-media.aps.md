# Optional banners and images

| ID | Priority | Status |
| --- | --- | --- |
| MEDIA | low | Complete |

**Last reviewed:** 2026-12-23

## Purpose

Give applications richer visuals without requiring graphics protocols for ordinary text screens.

## In Scope

Large text, text-mode image fallback and a separate evaluation of outbound graphics protocols.

## Work Items

### MEDIA-001: Render a scalable text banner

- **Intent:** Make short headings legible at different cell sizes.
- **Expected Outcome:** Provide themed block glyphs with alignment, clipping and plain-text fallback for unsupported clusters or insufficient space.
- **Validation:** `blood test -k banner_cells` compares centred and aligned examples at several widths, including zero width, joined emoji and unsupported glyphs.
- **Dependencies:** BASE-004
- Verification mapping: plans/verification/MEDIA-001.md
- **Files:** pkg/eddatui/{banner,banner_tests}.blood, docs/banner.md
- **Evidence:** Run banner_cells for alignment, redraw, style and grapheme-safe fallback. See [banner coverage](../../docs/banner.md).
- **Integration:** [PR #12](https://github.com/eddacraft/eddacraft-tui-blood/pull/12) at `963f509`.
- **Status:** Complete

### MEDIA-002: Evaluate outbound terminal images

- **Intent:** Establish what an application can actually display in each supported terminal.
- **Expected Outcome:** Render a generated checkerboard as half blocks. Evaluate outbound Kitty, Sixel and iTerm2 protocols separately, including detection, multiplexers, placement, repaint, removal and bounded image dimensions. Record unsupported and untested combinations explicitly.
- **Validation:** `blood test -k image_fallback` checks constrained dimensions, no-reply and text-only cases. Capture terminal and version evidence for each successful protocol. Decoder support alone cannot establish display support.
- **Dependencies:** BASE-004, TERM-001
- Verification mapping: plans/verification/MEDIA-002.md
- **Files:** pkg/eddatui/{image,image_tests}.blood, docs/{images,image-probe}.md
- **Evidence:** Run image_fallback for checked pixel bounds, text and grid routes. See [six display probes](../../docs/image-probe.md) for direct and multiplexed results. Defer the optional transport until the overlay dependency and recovery design are verified.
- **Integration:** [PR #12](https://github.com/eddacraft/eddacraft-tui-blood/pull/12) at `963f509`.
- **Status:** Complete

### MEDIA-003: Integrate proven image transports

- **Intent:** Make verified graphics support optional for consumers.
- **Expected Outcome:** Implement the transports selected after the probe. Reuse a negotiated capability result, respect overlay clipping and remove obsolete placements when resizing or leaving a screen. Keep the text fallback available.
- **Validation:** `blood test -k image_transport` compares outbound sequences with fixtures. Repeat display, cover, resize and exit on each claimed terminal. A failed transport must fall back without corrupting the next frame.
- **Dependencies:** MEDIA-002, KIT-001
- **Decision:** The [Linux checkerboard probe](../../docs/image-probe.md) supports an opt-in Kitty graphics experiment on direct WezTerm with per-image cleanup. Require live recovery from interrupted writes before any support claim. Retain the cell fallback everywhere else.
- Verification mapping: plans/verification/MEDIA-003.md
- **Files:** pkg/eddatui/image_transport*.blood, examples/image_probe, tests/observe_images.py, docs/{transport,image-display}.md
- **Evidence:** Test the Kitty route with image_transport. The [display observer](../../docs/image-display.md) compares placements, resize and recovery with clean fallback after interrupted query and replacement on direct Linux WezTerm.
- **Integration:** [PR #16](https://github.com/eddacraft/eddacraft-tui-blood/pull/16) at `9f60a8d`.
- **Status:** Complete
