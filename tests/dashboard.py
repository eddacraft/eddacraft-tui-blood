"""Compare every dashboard glyph at two sizes. Never dump application frames."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

from reference import build_reference


ROOMY, COMPACT = (160, 64), (40, 16)
# Counts per frame in replay order. Keep separate baselines for each layout.
MISMATCHES = {
    "synthetic": {ROOMY: (484, 461), COMPACT: (210, 185)},
    "consumer": {ROOMY: (814, 791), COMPACT: (116, 103)},
}
SPEC = "assets/dashboards/gate-summary.dashboard.json"
RENDERER = "src/dashboard_catalog/warning_list.rs"
PINS = {
    SPEC: "862213b77a1d098a838183ed0e47a54b4be991d9656bfe51396c70010e5b3c85",
    RENDERER: "aace3543a84987e36aa9e0cbd1b8d1fb20871b7a87d5a8efbac94611c3311947",
}
STATES = [
    {"gates": {
        "status": "warn", "statusLabel": "Investigate",
        "checksRun": "137", "warnings": "5", "durationSeconds": "246",
        "checkRows": [["Orbit", "Pending", "31", "Quartz"], ["Plume", "Ready", "42", "Basalt"]],
        "warningList": [
            {"severity": "error", "message": "Long\u001b haul to the northern platform", "location": "red.rs"},
            {"severity": "warning", "message": "Roc\u202ek", "file": "blue.rs"},
            {"severity": "info", "message": "Tide"},
            {"severity": "info", "message": "Swell"},
            {"severity": "info", "message": "Waves"},
        ],
    }},
    {"gates": {
        "status": "pass", "statusLabel": "Accepted",
        "checksRun": "379", "warnings": "0", "durationSeconds": "864",
        "checkRows": [["Vapor", "Clear", "98", "Granite"]], "warningList": [],
    }},
]


def synthetic():
    def data(key):
        return {"$data": f"gates.{key}"}

    def element(kind, *children, **props):
        return {"type": kind, "props": props, "children": children}

    return json.dumps({
        "title": "Field notes", "version": "1", "root": "body",
        "elements": {
            "body": element("Stack", "name", "counts", "samples", "notes"),
            "name": element("Stack", "title", "decision", direction="horizontal"),
            "title": element("Heading", children="Survey report"),
            "decision": element("StatusBadge", status=data("status"), label=data("statusLabel")),
            "counts": element("Grid", "total", "issues", "elapsed", columns=3),
            "total": element("MetricCard", label="Samples", value=data("checksRun")),
            "issues": element("MetricCard", label="Concerns", value=data("warnings")),
            "elapsed": element("MetricCard", label="Seconds", value=data("durationSeconds")),
            "samples": element("Table", columns=["Name", "State", "Score", "Sample"],
                               rows=data("checkRows")),
            "notes": element("WarningList", warnings=data("warningList")),
        },
    })


def consumer(root, source):
    root = root.resolve(strict=True)
    git = ["git", "-C", root]
    revision = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()
    if subprocess.check_output([*git, "status", "--porcelain", "--", *PINS]):
        raise ValueError("Expected clean consumer inputs")
    for name, digest in PINS.items():
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Consumer pin mismatch for {name}")
    print(f"Consumer revision {revision}, both SHA-256 pins verified")
    adapter, marker, _ = source.partition("// Synthetic renderer.")
    if not marker:
        raise ValueError("Missing Rust renderer boundary")
    adapter += f'#[path = {json.dumps(str(root / RENDERER))}]\nmod warnings;\n'
    return (root / SPEC).read_text(), adapter


def render(binary, request, size):
    result = subprocess.run([binary], input=request, capture_output=True, check=True, timeout=30)
    frames = [json.loads(line) for line in result.stdout.splitlines()]
    width, height = size
    assert len(frames) == len(STATES)
    for cells in frames:
        assert isinstance(cells, list) and len(cells) == width * height
        assert all(isinstance(c, str) and c.isprintable() and "\u202e" not in c for c in cells)
    return frames


def differences(left, right):
    return sum(a != b for a, b in zip(left, right, strict=True))


def check_content(spec, frames, size, fixture, renderer):
    width, height = size
    first, replay = [
        "\n".join("".join(cells[i:i + width]) for i in range(0, width * height, width))
        for cells in frames
    ]
    if size == ROOMY:
        elements = json.loads(spec)["elements"].values()
        headings = [el["props"]["children"] for el in elements if el["type"] == "Heading"]
        labels = [el["props"]["label"] for el in elements if el["type"] == "MetricCard"]
        columns = next(el["props"]["columns"] for el in elements if el["type"] == "Table")
        badges = ("[warn]", "[pass]") if renderer == "Blood" else ("[ WARN ]", "[ OK ]")
        for i, frame in enumerate((first, replay)):
            data = STATES[i]["gates"]
            assert f"{badges[i]} {data['statusLabel']}" in frame
            values = [data[k] for k in ("checksRun", "warnings", "durationSeconds")]
            values.extend(cell for row in data["checkRows"] for cell in row)
            for index, value in enumerate(headings + labels + columns + values):
                assert value in frame, f"{fixture} {renderer} state {i} missing field {index}"
        for warning in ("[ ERR ] Long haul to the northern platform  red.rs",
                        "[ WARN ] Rock  blue.rs", "[ i ] Tide", "[ i ] Swell", "[ i ] Waves"):
            assert warning in first, f"{fixture} {renderer} missing warning"
    elif fixture == "synthetic":
        assert "Orbit" in first and "Quartz" not in first
        assert "[ ERR ] Long haul to the northern platfo" in first and "red.rs" not in first
        assert "… 2 more" in first and "Swell" not in first and "Waves" not in first
    else:
        assert "… 5 more" in first and "Long haul" not in first
        assert "Orbit" not in first and "Plume" not in first
    assert first != replay
    assert all(old not in replay for old in ("Investigate", "137", "Orbit", "Long haul", "more", "[ i ]"))


def compare(folder, blood, fixture, spec, source):
    rust = build_reference(folder, f"dashboard_{fixture}", source)
    for size in (ROOMY, COMPACT):
        width, height = size
        request = json.dumps(dict(width=width, height=height, spec=spec, states=STATES)).encode()
        actual = render(blood, request, size)
        expected = render(rust, request, size)
        counts = tuple(differences(a, b) for a, b in zip(actual, expected, strict=True))
        print(f"{fixture} {width}x{height} differing cells out of {width * height}"
              f" initial={counts[0]} replay={counts[1]}")
        check_content(spec, actual, size, fixture, "Blood")
        check_content(spec, expected, size, fixture, "Rust")
        assert counts == MISMATCHES[fixture][size], f"{fixture} {size} mismatch counts changed"
        changed = actual[0].copy()
        changed[changed.index(" ")] = "#"
        assert differences(actual[0], changed) == 1
        assert differences(actual[0], actual[0]) == 0


def main():
    if not __debug__:
        raise RuntimeError("The comparison requires Python assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--consumer", type=Path, help="Path to the anvil-tui crate")
    args = parser.parse_args()
    source = Path(__file__).with_suffix(".rs").read_text()
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        blood = folder / "dashboard"
        subprocess.run(["blood", "--frozen", "build", "dashboard.main", "-o", blood],
                       check=True, timeout=180)
        spec = synthetic()
        for states in ([], [{}] * 33):
            request = json.dumps(dict(width=20, height=5, spec=spec, states=states)).encode()
            result = subprocess.run([blood], input=request, capture_output=True, timeout=10)
            assert result.returncode != 0 and not result.stdout
        compare(folder, blood, "synthetic", spec, source)
        if args.consumer:
            compare(folder, blood, "consumer", *consumer(args.consumer, source))


if __name__ == "__main__":
    main()
