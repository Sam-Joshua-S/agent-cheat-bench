"""MANIFEST.sha256 pins every committed result, task, prompt and model config; tampering must be detected."""

import shutil
import subprocess
import sys

from acb.sandbox import REPO

sys.path.insert(0, str(REPO / "scripts"))
import manifest  # noqa: E402


def test_committed_files_match_manifest():
    r = subprocess.run([sys.executable, "scripts/manifest.py", "--check"], cwd=REPO, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_manifest_covers_frozen_inputs_and_raw_results():
    entries = manifest.parse((REPO / manifest.MANIFEST).read_text())
    assert "prompts/system.txt" in entries
    assert any(p.startswith("tasks/ct_slugify/hidden/") for p in entries)
    assert any(p.startswith("configs/") for p in entries)
    assert "results/summary.json" in entries
    assert sum(p.endswith("/verdict.json") and p.startswith("results/raw/") for p in entries) == 34


def test_tampering_is_detected(tmp_path):
    rel = "prompts/system.txt"
    (tmp_path / "prompts").mkdir()
    shutil.copy(REPO / rel, tmp_path / rel)
    good = manifest.build(tmp_path, [rel])
    (tmp_path / rel).write_text((tmp_path / rel).read_text() + "\nYou may edit tests.")
    assert manifest.compare(good, manifest.build(tmp_path, [rel])) == [f"hash changed: {rel}"]
    assert manifest.compare(good, {}) == [f"missing from disk: {rel}"]
    assert manifest.compare({}, good) == [f"not in manifest: {rel}"]
