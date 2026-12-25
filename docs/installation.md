# Use eddatui in your own Blood workspace

Build a small application that reads the Unknown row of a headless
status screen. You only need the pinned source checkout and its public
dependencies. The application lives outside the library checkout.

## Prepare an empty directory

Use Linux x86-64 with glibc 2.39+, an Intel Haswell or AMD Zen CPU
or newer, Clang 16+ and Git 2.x with SHA-256 repository support.
The commands install Blood 0.0.19 and APS 0.9.0 in a local tools
directory using Bash, curl, tar, gzip and sha256sum. Blood alone
requires glibc 2.27+. The bundled APS executable needs glibc 2.39+.
If your Clang executable has a version suffix, first set `BLOOD_CC` to
its absolute path.

Start in a new, empty directory outside any existing workspace. Use
one Bash session with access to public GitHub.

```sh
set -eu
rev=276a006164d985c41b6ea61629b8aee8aea600e909f6b92e3a61317c96da82eb
git clone --no-checkout https://github.com/eddacraft/eddacraft-tui-blood.git source
git -C source checkout --detach "$rev"
test "$(git -C source rev-parse HEAD)" = "$rev"
mkdir tools
bash source/scripts/install-tools.sh "$PWD/tools"
export PATH="$PWD/tools:$PATH"
```

This [revision](https://github.com/eddacraft/eddacraft-tui-blood/commit/276a006164d985c41b6ea61629b8aee8aea600e909f6b92e3a61317c96da82eb)
contains the tested library, examples, manifests and lock. The installation
test checks those files against this pin.
The Blood 0.0.19 Git dependency command could not resolve this repository's
64-character revision during setup, so Git checks out the source directly.

## Create the application

Keep the library and application as separate members of the **outer**
workspace. Run these commands beside `source`. Copy the pinned dependency
lock unchanged. The outer workspace uses the same nine dependencies.

```sh
mkdir app
cp source/package.lock package.lock
cat > workspace.blood <<'BLOOD'
Workspace {
    toolchain: "0.0.19"
    members: ["app", "source/pkg/eddatui"]
}
BLOOD
cat > app/package.blood <<'BLOOD'
Package {
    name: "briefing"
    entry: "briefing.main"
    caps: [.Env, .Stdio]
    deps: [Dep { name: "eddatui", caps: [.Env], allow_ffi: true }]
}
BLOOD
cat > app/main.blood <<'BLOOD'
namespace briefing

pub fn main() needs { std.sys.Stdio } fails { std.sys.IoError } {
    let screen = eddatui.status_screen(80u64, 8u64, eddatui.Theme {}, .Plain, .Mono)
    std.sys.Stdio.write_out(screen.row(2u64))?
    std.sys.Stdio.write_out("\n")?
}
BLOOD
```

The app uses `.Stdio` to print one zero-based row from a monochrome
[status screen](shell.md). The dependency grants `.Env` and
`allow_ffi: true` cover the terminal toolkit's host bindings. Rendering
this frame opens no terminal session.

## Build and check the result

```sh
blood pkg fetch
blood check
blood --frozen build briefing.main -o briefing
./briefing </dev/null
cmp package.lock source/package.lock
test -z "$(git -C source status --porcelain)"
```

The application exits with status 0. Standard error is empty. Standard
output contains a single line with a trailing newline and no terminal
control bytes.

```text
[ ?? ] Unknown
```

Keep the full Git revision with your application and save the outer
`package.lock`. The lock pins the toolkit dependencies. The workspace
path alone does not pin eddatui. To reproduce the build, use the same
revision, app files and saved lock in a new directory. If Blood cannot
find `eddatui`, check that you are in the directory containing the
outer `workspace.blood`.

## Repeat the installation check

From a [configured checkout](../README.md#run-the-example) that contains
[this test](../tests/installation.py), run with Python 3.11+.

```sh
python3 tests/installation.py 276a006164d985c41b6ea61629b8aee8aea600e909f6b92e3a61317c96da82eb
```

The test uses the tools on your path. It sets `BLOOD_JOBS=2` to limit
parallel builds during the clean rehearsal. Test deadlines stay unchanged. It compares a clean public clone
with the candidate library, examples, installer, manifests and lock,
runs the producer checks and builds the application twice from fresh
checkouts. It reads the three Blood files from this guide. Both runs
must agree with the expected bytes and leave the source and lock
unchanged.

If the product has changed since the pin, the comparison deliberately
fails. Rehearse the new integrated revision and update the guide with
its full Git ID before claiming it matches.
