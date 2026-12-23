# Interactive flow graphs

| ID | Priority | Status |
| --- | --- | --- |
| FLOW | high | Complete |

**Last reviewed:** 2026-12-23

## Purpose

Determine what a terminal graph viewer needs beyond a layered layout engine, then implement the interactions that make large graphs navigable.

## In Scope

Layout feasibility, cell rasterisation, hit testing, viewport state and large graph navigation.

## Work Items

### FLOW-001: Test layered layout on a terminal grid

- **Intent:** Find out whether Blood's [Mermaid scene geometry](https://github.com/anomalyco/blood/blob/v0.0.19/pkg/mermaid/README.md) can produce usable cell coordinates.
- **Expected Outcome:** Prototype a scene-to-cell adapter with a terminal text measurer. Compare a diamond, cycle, disconnected nodes, nested groups and long Unicode labels. Record edge collisions, label clipping, time, memory and size limits. Choose reuse, a dedicated layout, or deferral with reasons.
- **Validation:** `blood test -k graph_probe` reproduces the cases with deterministic node IDs and saved frames. Document failures alongside successes. Keep follow-up implementation in Draft until a viable approach is selected.
- **Dependencies:** BASE-002
- Verification mapping: plans/verification/FLOW-001.md
- **Files:** `examples/graph_probe/`, `tests/fixtures/graph/`, `tests/observe_graph.py`, [observations](../../docs/flow.md)
- **Evidence:** Ten tests and 18 fresh Linux processes cover five scenes and a wrapped variant. The raw label clips at 80 columns. Six grapheme-safe lines preserve the label and edge. Keep interactive work in Draft pending QUAL-001.
- **Integration:** [PR #7](https://github.com/eddacraft/eddacraft-tui-blood/pull/7) at `9d1758d`.
- **Status:** Complete

### FLOW-002: Draw a selectable, pannable graph

- **Intent:** Keep the pointer target aligned with the visible graph as the camera moves.
- **Expected Outcome:** Render themed nodes, groups and routed edges into a clipped canvas. Support keyboard selection, click, drag, pan, zoom, fit and zoom-to-read after layout. Confine mouse capture to the graph session.
- **Validation:** `blood test -k graph_interaction` replays identical keyboard and pointer selections after resize, pan, zoom and node movement. Check first-frame fit, small viewports and mouse release on exit.
- **Dependencies:** FLOW-001, QUAL-001
- **Decision:** [QUAL-001](../../docs/feasibility.md) demonstrated bounded wrapping and a translated camera. Keep the clipping regression and both dense fixtures in the graph checks.
- Verification mapping: plans/verification/FLOW-002.md
- **Files:** pkg/eddatui/graph*.blood, examples/graph, examples/session_probe, tests/{graph_example,terminal_session}.py, docs/graph.md
- **Evidence:** Run graph_interaction for camera, pointer targets, drag and graph sessions. Compare the [viewer](../../docs/graph.md) with seven saved grids and exercise plain, keyboard and pointer paths on private PTYs.
- **Integration:** [PR #16](https://github.com/eddacraft/eddacraft-tui-blood/pull/16) at `9f60a8d`.
- **Status:** Complete

### FLOW-003: Restore context across graph changes

- **Intent:** Preserve the reader's location when inspecting or refreshing a large graph.
- **Expected Outcome:** Support drill-down and return, spotlight, change highlighting, collapsed groups and expansion of elided nodes. Preserve camera and selection on rebuild when the target survives. Define a fallback for removed nodes.
- **Validation:** `blood test -k graph_history` compares state and frames across drill-in, back, rebuild, removal and expansion on a synthetic dependency graph. Assert that returning does not refit a saved view.
- **Dependencies:** FLOW-002
- **Decision:** Promote after FLOW-002 integrated in #16 with tested camera placement, selection, input and cleanup. Preserve those behaviours on rebuild and return.
- Verification mapping: plans/verification/FLOW-003.md
- **Files:** pkg/eddatui/graph*.blood, examples/graph/history_tests.blood, docs/{graph,history}.md
- **Evidence:** Run graph_history from a separate consumer package. Compare complete styled frames after two returns, check camera retention across a resize, and verify that removal skips hidden targets. Exercise group and elision expansion, spotlight and the change list.
- **Integration:** [PR #17](https://github.com/eddacraft/eddacraft-tui-blood/pull/17) at `d694e40`.
- **Status:** Complete
