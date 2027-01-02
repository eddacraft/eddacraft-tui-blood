# Platform checks

The [PR workflow](../.github/workflows/check.yml) measures six targets.
A job name identifies the intended coverage. Check its checkout revision,
host architecture, tool versions and actual test counts in the run log.
See [qualification](qualification.md) for recorded observations.

| OS | CPU | Blood 0.0.30 | Checks on the target |
| --- | --- | --- | --- |
| Linux | x86-64 | Native | Full suite, private terminal tests, label consumer, APS and Rust comparisons |
| Linux | ARM64 | Native | Full suite, private terminal tests and label consumer |
| macOS | ARM64 | Native | Selected headless tests, label consumer and four private terminal cases |
| macOS | x86-64 | Linux emits LLVM IR | Clang builds and runs the label example |
| Windows | x86-64 | Linux emits LLVM IR | Clang builds and runs the label, session and wait probes |
| Windows | ARM64 | Linux emits LLVM IR | Clang builds and runs the label, session and wait probes |

## Native Blood

The [installer](../scripts/install-tools.sh) selects the archive by OS and
CPU and verifies SHA-256 before extraction. APS runs on Linux x86-64 only.
For an ARM64 checkout use the same [setup](../README.md#run-the-example)
with Python 3.13, Clang and Git with SHA-256 support. Linux ARM64 needs
Clang 18 or later. macOS ARM64 needs Apple Clang 17 or later. Use `shasum` on
macOS or `sha256sum` on Linux. Then run

```sh
export BLOOD_NO_VERDICT_CACHE=1
blood pkg fetch
blood check
blood --frozen check
git diff --exit-code -- package.lock
python3 tests/consumer.py
```

Run `blood test` on Linux. The full suite includes an observer that
needs Linux task IDs and `/proc`. On macOS the selected suites cover
package import, frame capture, themes, wrappers and the graph budget.
The private terminal checks cover nested entry refusal and borrowed
sessions with mouse reporting off and on.

```sh
for suite in package_smoke frame_harness shell_theme widget_wrapper graph_scale; do
  blood test -k "$suite"
done
python3 tests/terminal_session.py Terminal.test_owner Terminal.test_mouse Terminal.test_reuse Terminal.test_reuse_mouse
```

The first macOS run passed the selected headless tests and failed all
four final PTY comparisons. macOS records [the first descriptor write](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/sys/fcntl.h)
and marks [pending input on a return to canonical mode](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/kern/tty.c).
The observer now writes and consumes a marker before recording the
baseline. It queries the input queue before and after the session and
requires zero available bytes. It compares all terminal settings and
descriptor flags exactly, without masking bits or flushing input.

## Applications compiled on the target

The [pinned release](https://github.com/anomalyco/blood/releases/tag/v0.0.30)
has no native compiler archive for Intel macOS or Windows ARM64. Its
Windows x86-64 archive is experimental and the workflow does not use it.
On Linux x86-64 run `bash scripts/emit-platforms.sh /new/output/directory`
with Blood and LLVM 18 on the path. Set `LLVM_LINK` for a differently named
`llvm-link-18` executable. Pass that directory to the native jobs as
`ir`. The workflow retains the intermediate files for one day.

Intel macOS needs the LLVM modules combined before compilation because
separate objects cannot resolve the relative references between shards.
Windows uses each application's generated PowerShell build script and
the MSVC runtime. The [observer](../tests/linked_app.py) checks the Windows
binary architecture and gives each application ten seconds. It requires
exit zero, the single label line, plain session output and an unavailable
wait channel on Windows. The last two checks expect no control sequences.

A successful application run covers these examples with redirected streams.
It gives no native compiler, full suite, physical console or recovery
guarantee. A private PTY also leaves physical console behaviour untested.
