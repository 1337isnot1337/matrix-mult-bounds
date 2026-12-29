"""Verify the original inputs to two archived experiments and the live environment."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FROZEN = ROOT / "tests/fixtures/pins-801b63c"
# Update this pin when reviewing a new maintained verification environment.
LIVE_REQUIREMENTS_SHA256 = "b06e80b7c2d26a262d84dba3133b3b5ce2399a77b3e22688df4a5eba0a5d7c9e"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_dependency_pins(case, package, test_file):
    """Only requirements.txt moved. All other dependencies retain their paths."""
    manifest = json.loads((package / "manifest.json").read_text())["sha256"]
    sources = package / "sources.json"
    case.assertEqual(sha256(sources), manifest[sources.relative_to(ROOT).as_posix()])

    # Both manifests also pin the original tests that read the root requirements.
    test = Path(test_file).resolve().relative_to(ROOT)
    case.assertEqual(sha256(FROZEN / (test.name + ".txt")), manifest[test.as_posix()])

    dependencies = json.loads(sources.read_text())["local_dependencies"]
    case.assertEqual(sum(d["path"] == "requirements.txt" for d in dependencies), 1)
    for entry in dependencies:
        path = entry["path"]
        source = FROZEN / "requirements.txt.snapshot" if path == "requirements.txt" else ROOT / path
        with case.subTest(dependency=path):
            case.assertEqual(sha256(source), entry["sha256"])

    case.assertEqual(sha256(ROOT / "requirements.txt"), LIVE_REQUIREMENTS_SHA256)
