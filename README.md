# eddacraft-tui-blood

An experimental native Blood terminal component library. Render a headless
status screen, replay timed input and validate JSON dashboards without a
terminal. Use an explicit full-screen session for interactive Linux applications.
See the [roadmap](plans/index.aps.md) for platform and installation gaps.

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
The graph probe adds Mermaid as an example dependency. Tests alone use
`.Fs` for fixtures and `.Process` to run the PTY observer.

## Build a screen

- [Open a terminal session](docs/session.md), handle plain output and
  restore the caller’s terminal.
- [Measure styled text](docs/prepared.md) as UTF-8 chunks arrive.
- [Choose a theme and colour depth](docs/shell.md) and compose a header,
  status badges and a footer. The caller supplies terminal facts.
- [Parse and validate a dashboard](docs/spec.md) against the base vocabulary
  or a set of names supplied by the application.
- [Bind data and render components](docs/binding.md) with bounded traversal
  and sanitised display values.
- [Replay five Mermaid graphs](docs/flow.md) and inspect how conversion to
  terminal cells affects labels and edges. This is an experimental probe.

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
blood test -k graph_probe
blood test -k terminal_session
blood test -k prepared_text
python3 tests/consumer.py
```

The process tests build the example in a temporary directory, check exact
pipe output and compare terminal settings and bytes on a pseudo-terminal.
