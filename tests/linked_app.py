"""PAR-HOST@2. Exercise linked applications with redirected standard streams."""

import os
from pathlib import Path
import platform
import subprocess
import sys


def check(binary, stdout, stderr=b"", **settings):
    run = subprocess.run([binary], env=dict(os.environ, TERM="xterm-256color", **settings),
                         input=b"", capture_output=True, timeout=10, check=True)
    if (run.stdout, run.stderr) != (stdout, stderr):
        raise ValueError(f"{binary}: unexpected stdout {run.stdout!r}, stderr {run.stderr!r}")
    print(f"{binary}: exit 0, stdout {stdout!r}, stderr {stderr!r}")


def main(target, directory):
    print(platform.platform(), platform.machine(), platform.python_version(), flush=True)
    folder = Path(directory).resolve()
    if target == "label":
        check(folder / "label", b"eddacraft\n")
        return
    if platform.system() != "Windows":
        sys.exit("The fallback probes require a native Windows host")
    # Distinguish native ARM64 from a successfully emulated x64 build.
    machine = {"windows-x64": 0x8664, "windows-arm64": 0xAA64}[target]

    def executable(name):
        path = folder / name / "blood0.exe"
        with path.open("rb") as f:
            f.seek(0x3C)
            f.seek(int.from_bytes(f.read(4), "little"))
            if f.read(4) != b"PE\0\0" or int.from_bytes(f.read(2), "little") != machine:
                raise ValueError(f"{path}: expected a {target} application")
        return path

    check(executable("label"), b"eddacraft\n")
    check(executable("session_probe"), b"plain", EDDATUI_CASE="owner")
    check(executable("windows_probe"), b"", b"unavailable\n", EDDATUI_WINDOWS_PROBE="console")


if __name__ == "__main__":
    main(*sys.argv[1:])
