"""Observe runner processes through pipes only."""

import os
import subprocess

from probe_build import built_probe


def observe(binary, args, status=0, stdout=b"", stderr=b"", *, prepared="", empty=False):
    result = subprocess.run(
        [binary, *args],
        env=dict(os.environ, EDDATUI_RUNNER_PREPARED=prepared,
                 EDDATUI_RUNNER_EMPTY="1" if empty else "0"),
        stdin=subprocess.DEVNULL, capture_output=True, timeout=10,
    )
    actual = result.returncode, result.stdout, result.stderr
    if actual != (status, stdout, stderr):
        raise AssertionError((args, prepared, actual, (status, stdout, stderr)))
    if b"\x1b" in result.stdout or b"\x1b" in result.stderr:
        raise AssertionError((args, prepared, "terminal escape"))


if __name__ == "__main__":
    with built_probe("runner_probe") as probe:
        observe(probe, [], stdout=b"ok\n")
        observe(probe, ["--no-tui"], stdout=b"ok\n")
        for flag in ("-V", "--version"):
            observe(probe, [flag], stdout=b"tool 1.2.3\n")
        for flag in ("-h", "--help"):
            observe(
                probe, [flag], stdout=(
                    b"tool 1.2.3\n\nGlobal flags:\n  --help\n  --version\n"
                    b"  --theme <name>\n  --no-tui\n  --config <path>\n"
                    b"\nCommands:\n  run              Run the tool\n"
                    b"  doctor           Check setup\n  fail             Report failure\n"
                ),
            )
        for args, diagnostic in (
            (["--unknown"], b"unknown global flag --unknown\n"),
            (["--bad\x1b[2J\nflag"], b"unknown global flag --bad flag\n"),
            (["-z"], b"unknown global flag -z\n"),
            (["--config"], b"missing value for --config\n"),
            (["--theme"], b"missing value for --theme\n"),
            (["missing"], b"unknown command missing\n"),
        ):
            observe(probe, args, 1, stderr=diagnostic)
        observe(probe, [], 1, stderr=b"unknown command missing\n", prepared="missing")
        observe(probe, [], 1, stderr=b"no command selected\n", empty=True)
        for prepared in ("", "doctor"):
            args = [] if prepared else [
                "--theme=ember", "--config", "./my cfg/🌐.toml", "doctor",
                "--help", "--", "--unknown", "", "two words",
            ]
            observe(
                probe, args, 37,
                stdout="ember|./my cfg/🌐.toml|--help|--|--unknown||two words\n".encode(),
                prepared=prepared,
            )
        observe(probe, ["fail"], 1, stderr=b"cannot run\n")
        observe(probe, [], 1, stderr=b"cannot run\n", prepared="fail")
    print("runner pipes ok")
