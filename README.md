# eddacraft-tui-blood

An experimental native Blood terminal component library. Render a headless
status screen, replay timed input and render JSON dashboards without a
terminal. Use an explicit full-screen session for interactive Linux applications.
The [feasibility review](docs/feasibility.md) records what the examples
demonstrate. Check the [target matrix and measurements](docs/qualification.md)
and [Linux console observations](docs/console.md) before using an interactive
session. See the [roadmap](plans/index.aps.md) for remaining gaps.

## Run the example

Use [Blood 0.0.19](https://github.com/anomalyco/blood/releases/tag/v0.0.19),
Clang 16+ and Git. The package fetch retrieves the public dependencies pinned in
`package.lock`. On Linux x86-64, start in the repository root with an empty
tool directory outside the checkout.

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
with Clang 20.1.8. Keep the rest of the distribution together. If your Clang
binary has a version suffix, set `BLOOD_CC` to its absolute path.

## Package boundary

[The consumer](examples/label/main.blood) depends on
[eddatui](pkg/eddatui/label.blood) as a separate workspace package.
`eddatui.label(text, cols, rows)` renders untrusted text using the toolkit's
headless driver. Call `frame.row(index)` with a zero-based row index to read
the text without trailing spaces.

Both examples use `.Stdio` for stdout. Each dependency on `eddatui` grants
`.Env` and `allow_ffi: true`. The [library manifest](pkg/eddatui/package.blood)
grants both directly to `tui` and `terminal` for the toolkit's host bindings.
The label path uses synthetic terminal capabilities and never opens a
terminal or enters raw mode.

The library also uses `ui.tokens` without capabilities for text width.
The library uses Mermaid for graph geometry. Tests use `.Fs` for
fixtures and `.Process` to run Python observers. The optional Linux
qualification example reads its own peak memory from `/proc/self/status`
using `.Fs` and samples CPU time via a private clock binding.

## Build a screen

- [Edit part of a document](docs/editor.md) with protected context,
  line numbers and an optional save callback.
- [Stack notifications](docs/toasts.md) with measured wrapping and
  explicit overlay order.
- [Animate progress](docs/progress.md) for a single task or a group
  with a caller-supplied clock.
- [Render a responsive dashboard](docs/catalogue.md) with the built-in
  components and charts. HeatMap is a placeholder.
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

Pull requests run on Linux x86-64 with Python 3.11+ for the process tests.
The installer above verifies the Blood and APS 0.9.0 release archives.
The workflow skips Linux arm64, macOS, Windows and live console checks.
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
python3 tests/consumer.py
```

The process tests check pipe output and terminal restoration on private
pseudo-terminals. The worker shutdown check needs Linux
`/proc/<pid>/task/<tid>/wchan` to confirm a worker is blocked. Only the
event probe uses the Linux thread ID binding. The public library exposes
no new FFI symbols.
