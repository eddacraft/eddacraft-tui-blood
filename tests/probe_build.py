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
        work = Path(directory)
        for name in ("workspace.blood", "package.lock"):
            shutil.copy(ROOT / name, work / name)
        for name in ("pkg", "examples", ".blood/pkgs"):
            shutil.copytree(ROOT / name, work / name)
        binary = work / package.replace("_", "-")
        for args in (["check"], ["--frozen", "build", f"{package}.main", "-o", binary]):
            subprocess.run(
                ["blood", *args], cwd=work, stdin=subprocess.DEVNULL,
                check=True, timeout=120,
            )
        yield binary
