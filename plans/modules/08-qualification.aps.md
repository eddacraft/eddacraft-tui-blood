# Compatibility and release readiness

| ID | Priority | Status |
| --- | --- | --- |
| QUAL | medium | Complete |

**Last reviewed:** 2026-12-23

## Purpose

Give prospective users evidence for the capabilities and platforms they can rely on.

## In Scope

Prototype review, target qualification and an independently installable experimental candidate. Publishing a release is a separate decision.

## Work Items

### QUAL-001: Review the feasibility of the native library

- **Intent:** Decide which features justify continued development after the highest-risk experiments.
- **Expected Outcome:** Summarise the shell, streaming replay, custom dashboard, graph probe and terminal recovery results. Link reproducible cases and observed limitations. Move any follow-up without a viable design to Draft and update its dependants before closing this review. Record a recommendation for each feature.
- **Validation:** `aps lint --strict` and a fresh replay of the five examples or probes using their documented inputs. Confirm every recommendation cites an observed result or explicitly records missing evidence.
- **Dependencies:** BASE-003, TEXT-003, SPEC-003, FLOW-001
- Verification mapping: plans/verification/QUAL-001.md
- **Files:** docs/{feasibility,flow}.md, examples/graph_probe, tests/fixtures/graph
- **Evidence:** Replay the five cases in [feasibility](../../docs/feasibility.md) and run the 16 graph_probe tests. Keep the original clipping case alongside both dense frames for independent route review.
- **Integration:** [PR #11](https://github.com/eddacraft/eddacraft-tui-blood/pull/11) at `9628475`.
- **Status:** Complete

### QUAL-002: Qualify platforms and measure runtime behaviour

- **Intent:** Separate build success from usable interactive support.
- **Expected Outcome:** For Linux, macOS and Windows on x86-64 and arm64, distinguish build, headless, live console and recovery results. Record compiler, OS, terminal and architecture. Report idle CPU, frame latency distribution, memory and output bytes for the same streaming, scrolling and overlay traces. Mark untested combinations explicitly.
- **Validation:** `blood test` on the documented targets with per-target pass and skip counts. Attach native interactive evidence for each supported target, including resize, interrupted exit and a worker wake. Preserve failed cases and benchmark commands.
- **Dependencies:** QUAL-001, TERM-003, KIT-003, KIT-004, KIT-005
- Verification mapping: plans/verification/QUAL-002.md
- **Files:** examples/qualify, workspace.blood, tests/qualify.py, docs/{qualification,console}.md
- **Evidence:** Compare the [six targets and three matched traces](../../docs/qualification.md). On native Linux x86-64 in WezTerm a key, quiet wake, resize, normal exit and SIGINT passed. Five other target combinations and physical consoles remain untested.
- **Integration:** [PR #17](https://github.com/eddacraft/eddacraft-tui-blood/pull/17) at `d694e40`.
- **Status:** Complete

### QUAL-003: Rehearse installation from a pinned revision

- **Intent:** Verify the documented consumer experience before proposing a first tag.
- **Expected Outcome:** Publishable documentation covers installation, capability grants, minimal usage, feature availability, intentional differences and platform limits. Check licence and attribution for reused material. Optional graph and media work can remain deferred if clearly labelled.
- **Validation:** `blood check && blood test` from a clean clone. Build an independent sample against the candidate Git revision using only the documented instructions. Check the public matrix against the sample and test evidence. Do not create a tag or release as part of this item.
- **Dependencies:** QUAL-002, SPEC-004, KIT-002, TERM-004, TERM-005
- Verification mapping: plans/verification/QUAL-003.md
- **Files:** README.md, docs/{installation,attribution,session,spec}.md, docs/licences/eddacraft-tui.txt, tests/installation.py
- **Evidence:** Run the [clean clone and independent application check](../../docs/installation.md#repeat-the-installation-check) against `d694e40`. Compare the pinned source, lock and notices. See the [reuse inventory](../../docs/attribution.md) for the Rust licence differences. No publication or legal sign-off.
- **Integration:** [PR #18](https://github.com/eddacraft/eddacraft-tui-blood/pull/18) at `6e6daa7`.
- **Status:** Complete
