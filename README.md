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
curl -fL https://github.com/anomalyco/blood/releases/download/v0.0.19/blood-0.0.19-linux-x86_64.tar.gz -o "$tools/blood.tgz"
echo "1ed9c1a22f26a5de04901a0cd2ac4e5dc86fc74dc1151231d30cc01f88a1b9c8  $tools/blood.tgz" | sha256sum -c - &&
  tar -xzf "$tools/blood.tgz" -C "$tools" --exclude='*/std-archive/*'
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

The example uses `.Stdio` for stdout. Blood requires `.Env` and
`allow_ffi: true` on the consumer's edge to `eddatui` and the library's edge
to `tui`. The [workspace](workspace.blood) grants both through `tui` to
`terminal` for its host bindings. These grants cover the dependency graph.
The label path uses synthetic terminal capabilities and never opens a
terminal or enters raw mode.

## Check the checkout

Use Python 3.11+ on Linux for the process tests and APS 0.9.0 for plan lint.
Run `blood check` first after editing sources so frozen commands see the
accepted checkout.

```sh
blood check && blood test -k package_smoke
blood --frozen check
python3 tests/consumer.py
aps lint --strict
```

The process tests build the example in a temporary directory, check exact
pipe output and compare terminal settings and bytes on a pseudo-terminal.
