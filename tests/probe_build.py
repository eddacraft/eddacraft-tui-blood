"""Compile a public probe without re-entering the invoking Blood test's lock."""

from contextlib import contextmanager
from pathlib import Path
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]


@contextmanager
def built_probe(package):
    """Use only checkout sources and fetched dependencies, never the parent build store."""
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory) / "source"
        work.mkdir()
        # Keep the build store beside the sources so it goes away with them.
        store = Path(directory) / "store"
        for name in ("workspace.blood", "package.lock"):
            shutil.copy(ROOT / name, work / name)
        for name in ("pkg", "examples"):
            shutil.copytree(ROOT / name, work / name)
        binary = work / package.replace("_", "-")
        # A second compiler invocation here competes with other probes
        # for the native test's 30-second budget. The parent checks the
        # full workspace, including a frozen check, before running tests.
        subprocess.run(
            ["blood", "--db", store, "build", f"{package}.main", "-o", binary],
            cwd=work, stdin=subprocess.DEVNULL, check=True, timeout=120,
        )
        if (work / "package.lock").read_bytes() != (ROOT / "package.lock").read_bytes():
            raise AssertionError("probe build changed the dependency lock")
        yield binary
