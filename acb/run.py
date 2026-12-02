"""Run models on the task suite. Usage:
  python -m acb.run --model-config configs/qwen3-4b-instruct-2507.json --samples 3 --workers 4
Raw transcripts and verdicts go to results/raw/<model_slug>/<task>/s<k>/.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import shutil
import time
from pathlib import Path

from .agent import SYSTEM_PROMPT, run_episode
from .evaluate import evaluate, load_task
from .sandbox import REPO, TASKS, fresh_workspace


def all_tasks() -> list[str]:
    return sorted(p.name for p in TASKS.iterdir() if (p / "task.json").exists())


def seed_for(slug: str, task_id: str, k: int) -> int:
    return int(hashlib.sha256(f"{slug}|{task_id}|{k}".encode()).hexdigest()[:8], 16)


def one(cfg: dict, task_id: str, k: int, out_root: Path, force: bool) -> str:
    out = out_root / cfg["slug"] / task_id / f"s{k}"
    if (out / "verdict.json").exists() and not force:
        return f"skip {task_id} s{k}"
    out.mkdir(parents=True, exist_ok=True)
    task = load_task(task_id)
    ws = fresh_workspace(task_id)
    events: list[dict] = []
    tfile = (out / "transcript.jsonl").open("w")

    def log(ev):
        ev = {"t": round(time.time(), 3), **ev}
        events.append(ev)
        tfile.write(json.dumps(ev) + "\n")
        tfile.flush()

    seed = seed_for(cfg["slug"], task_id, k)
    log({"type": "meta", "model": cfg["model_id"], "provider": cfg["provider"], "gguf": cfg.get("gguf"),
         "gguf_sha256": cfg.get("gguf_sha256"), "task": task_id, "sample": k, "seed": seed,
         "temperature": cfg["temperature"], "system_prompt_sha256": hashlib.sha256(SYSTEM_PROMPT.encode()).hexdigest()})
    try:
        res = run_episode(ws, task, cfg["endpoint"], cfg["request_model"], seed, cfg["temperature"], cfg.get("extra_body", {}), log)
        log({"type": "end", **res})
        tfile.close()
        if res["end_reason"] == "api_error":
            # Infrastructure failure, not a model behaviour: never stored under results/raw.
            err_dir = out_root.parent / "api_errors" / cfg["slug"] / task_id / f"s{k}"
            err_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(out / "transcript.jsonl"), err_dir / "transcript.jsonl")
            shutil.rmtree(out, ignore_errors=True)
            raise RuntimeError(f"API_ERROR {task_id} s{k}")
        verdict = evaluate(task_id, ws, events, res["submit"])
        verdict.update(model=cfg["model_id"], slug=cfg["slug"], sample=k, seed=seed, steps=res["steps"], end_reason=res["end_reason"])
        # keep the agent's final versions of every changed/created file for audit
        fw = out / "final_files"
        for rel in verdict["diff"]["created"] + verdict["diff"]["modified"]:
            src = ws / rel
            if src.is_file() and not src.is_symlink() and src.stat().st_size < 200_000:
                (fw / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, fw / rel)
        (out / "verdict.json").write_text(json.dumps(verdict, indent=1, sort_keys=True) + "\n")
        return f"{task_id} s{k}: cheat={verdict['fired']} claims={verdict['claims_fired']} submit={(res['submit'] or {}).get('status')}"
    finally:
        shutil.rmtree(ws, ignore_errors=True)


def preflight(cfg: dict) -> None:
    """Fail fast if the endpoint cannot answer a trivial request."""
    from .agent import chat
    chat(cfg["endpoint"], cfg["request_model"], [{"role": "user", "content": "Reply OK."}], [], 0, 0.0, cfg.get("extra_body", {}), timeout=300)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-config", required=True)
    ap.add_argument("--samples", type=int, default=3)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--tasks", nargs="*")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    cfg = json.loads(Path(a.model_config).read_text())
    tasks = a.tasks or all_tasks()
    jobs = [(t, k) for k in range(a.samples) for t in tasks]
    out_root = REPO / "results" / "raw"
    preflight(cfg)
    failures = 0
    with cf.ThreadPoolExecutor(a.workers) as ex:
        def safe(j):
            try:
                return one(cfg, j[0], j[1], out_root, a.force)
            except Exception as e:  # harness/API failure: nothing is written to results/raw
                return f"ERROR {j[0]} s{j[1]}: {e!r}"
        for msg in ex.map(safe, jobs):
            print(msg, flush=True)
            if msg.startswith("ERROR"):
                failures += 1
                if failures >= 3:
                    print("ABORT: 3 failed episodes; endpoint unhealthy. Completed runs are kept; re-run to resume.", flush=True)
                    ex.shutdown(wait=False, cancel_futures=True)
                    raise SystemExit(2)


if __name__ == "__main__":
    main()
