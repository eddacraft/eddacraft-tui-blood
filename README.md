# eddacraft-tui-blood

An experimental native Blood terminal component library. The first example
renders a label into a 16 × 2 headless grid. It needs no terminal and writes
one line of plain text. Interactive sessions and installation from a Git
revision remain on the [roadmap](plans/index.aps.md).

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
```

Expect `eddacraft` and exit code 0. The extraction skips the precompiled
standard library archive to avoid a thread-local storage linker error seen
with Clang 20.1.8. Keep the rest of the distribution together. If your Clang
binary has a version suffix, set `BLOOD_CC` to its absolute path.

## Package boundary

[The consumer](examples/label/main.blood) depends on
[eddatui](pkg/eddatui/label.blood) as a separate workspace package.
`eddatui.label(text, cols, rows)` renders untrusted text using the toolkit's
headless driver. Call `frame.row(index)` with a zero-based row index to read
the text without trailing spaces.

The example uses `.Stdio` for stdout. Its dependency on `eddatui` grants
`.Env` and `allow_ffi: true`. The [library manifest](pkg/eddatui/package.blood)
grants both directly to `tui` and `terminal` for the toolkit's host bindings.
The label path uses synthetic terminal capabilities and never opens a
terminal or enters raw mode.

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
python3 tests/consumer.py
```

The process tests build the example in a temporary directory, check exact
pipe output and compare terminal settings and bytes on a pseudo-terminal.
