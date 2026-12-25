# Sources and attribution

Use the [project licence](../LICENSE) and the source records below
when reviewing a checkout for reuse. This inventory covers the library,
its examples and its test material. A specific binary or distribution
needs a separate review.

## Material from eddacraft-tui

The behavioural reference is [eddacraft-tui 0.6.0](https://github.com/eddacraft/eddacraft-tui/tree/694ef32d9cdef586d4d8a3bcb242318320c90c07)
at `694ef32d9cdef586d4d8a3bcb242318320c90c07`. The Blood implementation
uses its own APIs and rendering code.

**Copyright 2026 eddacraft, Inc.** The Rust manifest identifies Apache-2.0.
The [original licence text](licences/eddacraft-tui.txt) is included
verbatim. Its sections 6 and 9 differ from this repository's licence in
their wording about trademarks and warranty or support. Its appendix
includes the copyright line above. There was no separate NOTICE file in
that revision. Keep both texts available for review before distribution.

| Material here | Source at the Rust revision | Treatment |
| --- | --- | --- |
| [Three dashboards and catalogue names](../tests/fixtures/json_render) | [Fixture directory and provenance](https://github.com/eddacraft/eddacraft-tui/tree/694ef32d9cdef586d4d8a3bcb242318320c90c07/tests/fixtures/json_render) | All four JSON files match byte for byte. The Rust fixture guide credits `@eddacraft/render` templates and registry names. |
| [Colour table](../pkg/eddatui/theme.blood) | `src/theme/depth.rs` | Adapted palette and role mappings from `src/theme/eddacraft.rs` and 19 swatches, including the brand-and-design 2.x terminal token mappings. |
| [Reference cells](frames.md#reference-frames) | `src/theme/snapshots` | Transcribed two 12-cell crops with their styles. |
| [Spinners](../pkg/eddatui/spinner.blood) and [status text](../pkg/eddatui/status.blood) | `src/widgets/spinner.rs`, `src/widgets/status_badge.rs` | Reused frame sequences, timing values and eight badge labels and markers. |
| Notification, status, rendering and command fixtures | `src/widgets/toast.rs`, `src/osc7501.rs`, `src/json_render/renderer.rs`, `src/runner.rs` | Selected messages, a toast crop, protocol samples, marker and diagnostic text. |

The [Rust acknowledgements](https://github.com/eddacraft/eddacraft-tui/blob/694ef32d9cdef586d4d8a3bcb242318320c90c07/README.md#acknowledgements)
credit joshuaboys/pretext-tui and Cheng Lou’s Pretext, Cursive’s
`StackView`, vyfor/animate and eddacraft’s TUIDASH work. The native
Blood package has no Cargo dependencies. The [test-only Rust
builder](../tests/reference.py) uses the public source checkout and a
[Cargo lockfile](../tests/reference/Cargo.lock) for the benchmark and
dashboard comparisons. Application-specific source is supplied separately
for the optional local dashboard check.

The [graph frames](flow.md) come from the Blood probe. Its short cycle
input also appears in Blood’s Mermaid layout tests. The [checkerboards](image-display.md)
are generated from synthetic RGB values. The [banner alphabet](banner.md)
is an original set of block glyphs.

## Blood packages and build tools

The [lockfile](../package.lock) selects nine packages at
[anomalyco/blood revision 2d107f1](https://github.com/anomalyco/blood/tree/2d107f137191b2c89b36998034017627a48fbf34).
The [library](../pkg/eddatui/package.blood) depends directly on `tui`,
`terminal`, `ui.tokens` and `mermaid`. The remaining packages are `ansi`,
`color`, `fuzzy`, `ui.doc` and `xml`. Package fetch retrieves the sources.

The [installer](../scripts/install-tools.sh) verifies Blood 0.0.19 and
APS 0.9.0 archives separately. Only the Linux x86-64 installer includes
APS, which checks the plans. Blood’s archive
includes the following files in the tool directory.

| File | What to check |
| --- | --- |
| `LICENSE` | MIT, Copyright (c) 2026 Anomaly |
| `UNICODE-LICENSE.txt` | Unicode License V3, Copyright © 1991-2026 Unicode, Inc. |
| `THIRD-PARTY-NOTICES.md` | Full distribution notices, including notcurses and Ghostty octant tables in `terminal`, Ghostty key test vectors and OpenTUI conformance examples |

These files describe the tool distribution. They do not establish which
tables, tests or other material a particular build links.

## Check a refresh

With the reference repository next to the Blood checkout, run the
[fixture comparison](spec.md#reproduce-the-checks) and
[snapshot extraction](frames.md#reference-frames). From the Blood root,
verify the retained licence with

```sh
rev=694ef32d9cdef586d4d8a3bcb242318320c90c07
git -C ../eddacraft-tui show "${rev}:LICENSE" | cmp - docs/licences/eddacraft-tui.txt
```

A successful comparison prints nothing. Review any differences and the
upstream notices whenever changing the source revision.
