"""Build a comparison binary against the public Rust source in a temporary crate."""

import json
import os
from pathlib import Path
import subprocess

REVISION = "694ef32d9cdef586d4d8a3bcb242318320c90c07"


def build_reference(folder: Path, name: str, source: str) -> Path:
    """Use an isolated Cargo project. Callers own its temporary parent."""
    root = Path(os.environ["EDDACRAFT_TUI"]).resolve(strict=True)
    git = ["git", "-C", root]
    if (subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip() != REVISION
            or subprocess.check_output([*git, "status", "--porcelain"])):
        raise ValueError(f"Expected a clean eddacraft-tui checkout at {REVISION}")
    crate = folder / name
    (crate / "src").mkdir(parents=True)
    (crate / "src/main.rs").write_text(source)
    (crate / "Cargo.toml").write_text(f"""[package]
name = "tui-reference"
version = "0.0.0"
edition = "2024"
publish = false

[[bin]]
name = "{name}"
path = "src/main.rs"

[dependencies]
eddacraft-tui = {{ path = {json.dumps(str(root))}, features = ["json-render"] }}
ratatui = "0.30"
serde_json = "1"
libc = "0.2"
""")
    lock = Path(__file__).with_name("reference") / "Cargo.lock"
    (crate / "Cargo.lock").write_bytes(lock.read_bytes())
    target = Path(os.environ.get("CARGO_TARGET_DIR", crate / "target")).resolve()
    subprocess.run(["cargo", "build", "--locked", "--release", "--target-dir", target],
                   check=True, cwd=crate, timeout=480)
    return target / "release" / name
