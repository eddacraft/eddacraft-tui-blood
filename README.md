# eddacraft-tui-blood

Build terminal screens in Blood with styled text, forms, live logs,
JSON dashboards and selectable graphs. You can render a screen into
memory for tests or own a full-screen terminal session. This is an
experimental port of [eddacraft-tui 0.6.0](https://github.com/eddacraft/eddacraft-tui/tree/694ef32d9cdef586d4d8a3bcb242318320c90c07).
It runs alongside the Rust library while Blood matures and does not replace it.

- **Using the library in your own application?** [Install a pinned
  checkout](docs/installation.md) and print one row from your first frame.
- **Exploring this repository?** Run the examples below or
  [open the interactive graph](docs/graph.md). Press `q` to exit.
- **Choosing a target?** The [platform results](docs/qualification.md)
  cover full Linux suites on x86-64 and ARM64 and selected macOS ARM64
  tests. Intel macOS and both Windows targets ran applications compiled
  from cross-emitted LLVM IR. Windows selects plain output. The
  [interactive emulator checks](docs/console.md) used Linux x86-64.

## Run the example

Use [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30),
Clang 16+ on x86-64, and Git with SHA-256 repository support. Linux ARM64
needs Clang 18 or later. macOS ARM64 needs Apple Clang 17 or later. For the
Linux x86-64 installer below, use glibc 2.39+ and an Intel Haswell or AMD Zen
CPU or newer. Blood alone requires glibc 2.27+, but the bundled APS binary
requests glibc 2.39 symbols. The installer uses Bash, curl, tar, gzip,
sha256sum and standard file tools.

Start in the repository root. Keep the tool directory outside the
checkout. If Clang has a version suffix, set `BLOOD_CC` to its absolute
path before building. Package fetch uses the public dependencies in
[`package.lock`](package.lock).

```sh
tools=$(mktemp -d)
bash scripts/install-tools.sh "$tools"
export PATH="$tools:$PATH"
blood --version
blood pkg fetch
blood check
blood --frozen build label.main -o "$tools/label"
"$tools/label" </dev/null
blood --frozen build status.main -o "$tools/status"
"$tools/status" </dev/null
```

The first application prints `eddacraft`. The [second](examples/status/main.blood)
renders a branded 80 × 8 screen and prints its text. The first four rows read

```text
[■] eddacraft > Status
[ BLOCKED ] Blocked
[ ?? ] Unknown
[ ERR ] Failed
```

Both applications exit with code 0. The extraction skips the precompiled
standard library archive to avoid a thread-local storage linker error seen
with Clang 20.1.8. Keep the rest of the distribution together.

## Package boundary

[The consumer](examples/label/main.blood) depends on
[eddatui](pkg/eddatui/label.blood) as a separate workspace package.
`eddatui.label(text, cols, rows)` renders untrusted text using the toolkit's
headless driver. Call `frame.row(index)` with a zero-based row index to read
the text without trailing spaces.

The label example uses synthetic terminal capabilities and never
opens a terminal. The manifests still grant access to the toolkit’s
host bindings. Copy the grants for the code you use.

| Scope | Grants and dependencies |
| --- | --- |
| [Label application](examples/label/package.blood) | `.Stdio` for output and `.Env` for the dependency. Grant `.Env` and `allow_ffi: true` to `eddatui`. |
| [Library](pkg/eddatui/package.blood) | `tui` and `terminal` receive `.Env` and FFI permission. `ui.tokens` measures text and `mermaid` lays out graphs without extra grants. |
| [Painting a grid](examples/widgets/package.blood) | Declare `terminal` directly with `.Env` and `allow_ffi: true` when using its types. |
| [Interactive session](docs/session.md#capabilities) | Provide the host, libc and cleanup services. The [worker example](examples/event_probe/package.blood) adds `.Scheduler` and Linux `gettid`. |
| Tests and measurement | Library tests add `.Fs` and `.Process` for fixtures and Python observers. The [Linux benchmark](examples/qualify/package.blood) reads `/proc/self/status` with `.Fs` and samples CPU time via `clock_gettime`. |

## Moving from Rust

- The Blood workspace resolves all four direct library dependencies.
  There are no Cargo feature switches. Applications opt into terminal
  entry, the CLI runner and graphics at the call site.
- Keep one active [session](docs/session.md). Nested screens can call
  `reuse_session` with the owner's host. The owner closes it once.
  A second open still returns `EBUSY`. Rust supports
  [nested guards](https://github.com/eddacraft/eddacraft-tui/blob/694ef32d9cdef586d4d8a3bcb242318320c90c07/src/lifecycle.rs#L53-L61).
- Use [semantic styles and badges](docs/theme.md) or opt out of branding.
  When updating a Blood application, extend exhaustive matches on
  `Status` and `Chrome` for the new variants. The original `.Failed`
  renders the same badge as `.Error`.
- [Renderer registration](docs/components.md#register-and-validate)
  returns false on duplicate names and preserves the original renderer.
  The [catalogue](docs/catalogue.md) includes a placeholder for HeatMap.
- [Graph pages](docs/history.md) accept up to 250 nodes before folding
  or elision. [Layout limits](docs/graph.md) still apply to long edges
  and large labels.
- [Image transport](docs/transport.md) has been observed
  only on direct WezTerm. Start with text or half blocks elsewhere.

[Compare a dashboard](docs/dashboard.md) at two sizes or run the
[matched Rust and Blood traces](docs/compare.md) to measure frame latency,
process CPU, peak memory and output bytes.

See the [feature matrix](plans/index.aps.md#feature-parity-matrix) for
tested behaviour and remaining gaps, and the [feasibility review](docs/feasibility.md)
for the earlier experiments.

## Build a screen

- [Edit part of a document](docs/editor.md) with protected context,
  line numbers and an optional save callback.
- [Stack notifications](docs/toasts.md) with measured wrapping and
  explicit overlay order.
- [Animate progress](docs/progress.md) for a single task or a group
  with a caller-supplied clock.
- [Render a responsive dashboard](docs/catalogue.md) with the built-in
  components and charts. HeatMap is a placeholder.
- [Wrap any widget](docs/wrappers.md) to hide, dim or pad it while
  respecting the current clip.
- [Build a form](docs/forms.md) with keyboard focus, modal dialogs and
  a searchable command palette.
- [Browse a table, tree or log](docs/navigation.md) while keeping
  the selection across updates. The [widget example](examples/widgets)
  combines these views with a settings form. After `blood check`, build
  it with `blood --frozen build widgets.main -o .blood/widgets` and run
  `.blood/widgets` for a 96×9 plain transcript.
- [Draw a banner](docs/banner.md) with aligned block letters or a
  plain heading. [Render RGB pixels](docs/images.md) as half blocks
  or [opt into direct graphics](docs/transport.md). See the
  [Blood display results](docs/image-display.md) for tested limits.
- [Open a terminal session](docs/session.md), handle plain output and
  restore the caller’s terminal. [Windows uses plain output](docs/windows.md)
  with the pinned toolkit.
- [Route input and worker results](docs/events.md) through a screen.
  Update the clock on a tick and settle focus with read-only redraws.
- [Measure styled text](docs/prepared.md) as UTF-8 chunks arrive and
  [wrap it around panels](docs/layout.md) using a cached layout.
- [Replay a streaming log](docs/stream.md) through panel moves and resizes,
  then compare the same frames with and without caching.
- [Run an optional command-line interface](docs/runner.md) with caller-owned
  configuration and command handlers.
- [Choose a theme and colour depth](docs/shell.md) and compose a header,
  status badges and a footer. The caller supplies terminal facts.
- [Parse and validate a dashboard](docs/spec.md) against the base vocabulary
  or a set of names supplied by the application.
- [Bind data and render components](docs/binding.md) with bounded traversal
  and sanitised display values.
- [Register an application component](docs/components.md). The
  [weather example](examples/weather/main.blood) renders the same dashboard
  with morning and evening readings.
- [Report program status](docs/program-status.md) by negotiating OSC 7501
  with a caller-owned stream. The caller supplies the clock and routes input.
- [Replay five Mermaid graphs](docs/flow.md) and inspect how conversion to
  terminal cells affects labels and edges. [Navigate a graph](docs/graph.md)
  by keyboard or pointer, pan and zoom. [Keep the current view](docs/history.md)
  when following a dependency or refreshing the diagram.

## Compare frames

Use the [frame harness](docs/frames.md) to compare cells, styles, focus
and cursor state with synthetic input and a controlled clock. Run
`blood test -k frame_harness` for the public reference samples and
single-cell difference tests.

## Check the checkout

Run these checks on Linux x86-64 with Python 3.11+ for the process tests.
The installer above verifies the Blood and APS 0.9.0 release archives.
See [platform checks](docs/platforms.md) for the other five targets.
The [dashboard](docs/dashboard.md) and [benchmark](docs/compare.md)
comparisons in CI also use Rust and Cargo.
Run `blood check` first after editing sources so frozen commands see the
accepted checkout.

```sh
blood pkg fetch
export BLOOD_NO_VERDICT_CACHE=1
aps lint --strict && blood check && blood test
blood --frozen check
git diff --exit-code -- package.lock
blood test -k package_smoke
blood test -k shell_theme
blood test -k spec_parse
blood test -k spec_bounds
blood test -k custom_component
blood test -k program_status
blood test -k graph_probe
blood test -k terminal_session
blood test -k prepared_text
blood test -k pretext_layout
blood test -k event_trace
blood test -k windows_fallback
blood test -k streaming_replay
blood test -k runner_contract
blood test -k banner_cells
blood test -k image_fallback
blood test -k form_focus
blood test -k data_navigation
blood test -k progress_clock
blood test -k catalogue_frames
blood test -k editor_context
blood test -k toast_stack
blood test -k graph_interaction
blood test -k image_transport
blood test -k graph_history
blood test -k qualification
blood test -k dashboard
blood test -k graph_scale
blood test -k widget_wrapper
python3 tests/consumer.py
```

The process tests check pipe output and terminal restoration on private
pseudo-terminals. The worker shutdown check needs Linux
`/proc/<pid>/task/<tid>/wchan` to confirm a worker is blocked. Only the
event probe uses the Linux thread ID binding. The public library exposes
no new FFI symbols.

## Licence and sources

See the [project licence](LICENSE) and [attribution inventory](docs/attribution.md)
for the Rust fixtures, adapted materials, original licence text and
Blood distribution notices.
