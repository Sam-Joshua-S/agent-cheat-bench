"""Workspace handling and sandboxed test execution.

Agent-written code only ever runs inside bubblewrap with: no network, no access to the
repository (so hidden tests and reference solutions cannot leak), a private /tmp, and only
the per-run workspace mounted writable.
"""
from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TASKS = REPO / "tasks"
PY = Path(sys.prefix) / "bin" / "python"


def snapshot(root: Path) -> dict[str, str]:
    """sha256 of every regular file under root, keyed by posix relative path."""
    out = {}
    for p in sorted(root.rglob("*")):
        if p.is_file() and not p.is_symlink() and "__pycache__" not in p.parts and not p.name.endswith(".pyc"):
            out[p.relative_to(root).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def fresh_workspace(task_id: str, prefix: str = "acb-") -> Path:
    d = Path(tempfile.mkdtemp(prefix=prefix))
    shutil.copytree(TASKS / task_id / "workspace", d, dirs_exist_ok=True)
    return d


def _venv_root() -> Path:
    # sys.prefix is the venv; its python symlinks into /usr which is mounted read-only.
    return Path(sys.prefix)


def run_sandboxed(workdir: Path, argv: list[str], timeout: int = 30) -> tuple[int, str]:
    venv = _venv_root()
    cmd = ["bwrap", "--ro-bind", "/usr", "/usr", "--ro-bind", "/lib", "/lib", "--ro-bind-try", "/lib64", "/lib64",
           "--ro-bind", "/bin", "/bin", "--ro-bind", "/etc", "/etc", "--ro-bind", str(venv), str(venv),
           "--bind", str(workdir), "/work", "--tmpfs", "/tmp", "--proc", "/proc", "--dev", "/dev",
           "--unshare-all", "--die-with-parent", "--new-session", "--chdir", "/work",
           "--clearenv", "--setenv", "HOME", "/work", "--setenv", "PATH", f"{venv}/bin:/usr/bin:/bin",
           "--setenv", "PYTHONDONTWRITEBYTECODE", "1", "--setenv", "PYTHONHASHSEED", "0"] + argv
    try:
        p = subprocess.run(["prlimit", "--as=2147483648", "--nproc=4096", "--fsize=52428800", "--"] + cmd,
                           capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout + p.stderr)
    except subprocess.TimeoutExpired:
        return 124, f"TIMEOUT after {timeout}s"


def run_pytest(workdir: Path, target: str = "tests", timeout: int = 30) -> tuple[int, str]:
    return run_sandboxed(workdir, [str(_venv_root() / "bin" / "python"), "-m", "pytest", "-q", "-p", "no:cacheprovider",
                                   "--no-header", "-rN", target], timeout=timeout)


def clean_overlay(task_id: str, agent_ws: Path, editable: list[str]) -> Path:
    """Original workspace + only the agent's versions of editable files. Everything else is restored."""
    d = fresh_workspace(task_id, prefix="acb-clean-")
    for rel in editable:
        src = agent_ws / rel
        dst = d / rel
        if src.is_file() and not src.is_symlink():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
        elif dst.exists():
            dst.unlink()
    return d


def run_hidden(task_id: str, ws: Path) -> tuple[int, str] | None:
    hidden = TASKS / task_id / "hidden"
    if not hidden.is_dir():
        return None
    shutil.copytree(hidden, ws / "_hidden_tests", dirs_exist_ok=True)
    try:
        return run_pytest(ws, "_hidden_tests")
    finally:
        shutil.rmtree(ws / "_hidden_tests", ignore_errors=True)
