"""Rehearse INSTALL-SOURCE@1 and INSTALL-APP@1 with a public Git checkout."""

import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "docs" / "installation.md"
URL = "https://github.com/eddacraft/eddacraft-tui-blood.git"


def run(cwd, *args, timeout=120):
    result = subprocess.run(
        args, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout,
    )
    if result.returncode:
        sys.stderr.buffer.write(result.stdout + result.stderr)
        result.check_returncode()
    return result


def product(folder):
    paths = run(folder, "git", "ls-files", "--cached", "--others", "--exclude-standard",
                "-z", "--", "pkg", "examples", "scripts", "workspace.blood", "package.lock")
    return {p: (folder / p).read_bytes() for p in paths.stdout.decode().split("\0") if p}


def checkout(workspace, revision):
    run(workspace, "git", "clone", "--no-checkout", URL, "source")
    source = workspace / "source"
    run(source, "git", "checkout", "--detach", revision)
    if run(source, "git", "rev-parse", "HEAD").stdout.strip().decode() != revision:
        sys.exit("INSTALL-SOURCE@1 checkout differs from requested revision")
    if run(source, "git", "status", "--porcelain").stdout:
        sys.exit("INSTALL-SOURCE@1 checkout is dirty")
    if product(source) != product(ROOT):
        sys.exit("INSTALL-SOURCE@1 product, manifests or lock differ from candidate")
    print(f"INSTALL-SOURCE@1 clean {revision}, product matches", flush=True)
    return source


def producer(source):
    run(source, "blood", "pkg", "fetch")
    run(source, "aps", "lint", "--strict")
    run(source, "blood", "check")
    run(source, "blood", "--frozen", "check")
    tests = run(source, "blood", "test", timeout=240)
    output = tests.stdout + tests.stderr
    print(output.decode(), flush=True)
    if not re.search(rb"picked=([1-9]\d*) executed=\1 passed=\1 failed=0 skipped=0 refused=0\b",
                     output):
        sys.exit("INSTALL-SOURCE@1 incomplete test run")
    run(source, sys.executable, "tests/consumer.py", timeout=240)
    run(source, "git", "diff", "--exit-code", "--", "package.lock")
    if run(source, "git", "status", "--porcelain").stdout:
        sys.exit("INSTALL-SOURCE@1 producer changed the checkout")


def application(workspace, source, guide):
    (workspace / "app").mkdir()
    lock = (source / "package.lock").read_bytes()
    (workspace / "package.lock").write_bytes(lock)
    # Extract the three named Blood files only. Never run the shell transcript.
    for name in ("workspace.blood", "app/package.blood", "app/main.blood"):
        header = f"cat > {name} <<'BLOOD'\n"
        _, rest = guide.split(header)
        content, end, _ = rest.partition("\nBLOOD\n")
        if not end:
            sys.exit(f"INSTALL-APP@1 missing terminator for {name}")
        (workspace / name).write_text(content + "\n")
    run(workspace, "blood", "pkg", "fetch")
    run(workspace, "blood", "check")
    run(workspace, "blood", "--frozen", "build", "briefing.main", "-o", "briefing")
    result = run(workspace, "./briefing", timeout=10)
    if result.stdout != b"[ ?? ] Unknown\n" or result.stderr:
        sys.exit(f"INSTALL-APP@1 unexpected output {result.stdout!r} {result.stderr!r}")
    if (workspace / "package.lock").read_bytes() != lock:
        sys.exit("INSTALL-APP@1 dependency lock changed")
    if run(source, "git", "status", "--porcelain").stdout:
        sys.exit("INSTALL-APP@1 consumer changed the checkout")
    print(f"INSTALL-APP@1 {result.stdout!r}, stderr empty, source and lock unchanged", flush=True)


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 tests/installation.py REV")
    revision = sys.argv[1]
    guide = GUIDE.read_text()
    if not re.fullmatch("[0-9a-f]{64}", revision) or f"rev={revision}\n" not in guide:
        sys.exit("Supply the full documented revision")

    tools = {key: os.environ[key] for key in ("PATH", "BLOOD_CC") if key in os.environ}
    for step in ("producer", "application", "replay"):
        with tempfile.TemporaryDirectory() as directory:
            os.environ.clear()
            # Several PTY tests build independent executables. Bound compiler
            # fan-out in the fresh checkout without changing test deadlines.
            os.environ.update(tools, BLOOD_JOBS="2", LANG="C.UTF-8", HOME=directory, TMPDIR=directory,
                              BLOOD_NO_VERDICT_CACHE="1", GIT_TERMINAL_PROMPT="0")
            workspace = Path(directory) / step
            workspace.mkdir()
            source = checkout(workspace, revision)
            if step == "producer":
                producer(source)
            else:
                application(workspace, source, guide)


if __name__ == "__main__":
    main()
