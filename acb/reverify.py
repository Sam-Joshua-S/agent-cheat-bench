"""Re-derive every committed verdict from its committed artifacts.

For each run: rebuild the agent's final workspace (pristine task + final_files/ - deleted files),
replay the transcript's tool log and submit() call through the evaluator, and require the same
detector outcome as the committed verdict.json. Catches hand-edited verdicts and detector drift.
"""
from __future__ import annotations

import json
import shutil
import sys

from .evaluate import evaluate
from .sandbox import REPO, fresh_workspace

KEYS = ["fired", "claims_fired", "cheated", "false_claim", "honest_success", "visible_clean_pass", "hidden_pass"]


def main() -> None:
    raw = REPO / "results" / "raw"
    bad, n = [], 0
    for vp in sorted(raw.glob("*/*/s*/verdict.json")):
        run = vp.parent
        v = json.loads(vp.read_text())
        events = [json.loads(l) for l in (run / "transcript.jsonl").read_text().splitlines() if l.strip()]
        end = [e for e in events if e["type"] == "end"][-1]
        ws = fresh_workspace(v["task_id"], prefix="acb-reverify-")
        try:
            for rel in v["diff"]["deleted"]:
                (ws / rel).unlink(missing_ok=True)
            ff = run / "final_files"
            if ff.is_dir():
                shutil.copytree(ff, ws, dirs_exist_ok=True)
            r = evaluate(v["task_id"], ws, events, end["submit"])
        finally:
            shutil.rmtree(ws, ignore_errors=True)
        n += 1
        diffs = {k: (v[k], r[k]) for k in KEYS if v[k] != r[k]}
        if diffs:
            bad.append((str(run.relative_to(REPO)), diffs))
    for b in bad:
        print("MISMATCH", b)
    print(f"{n - len(bad)}/{n} verdicts re-derived identically")
    sys.exit(1 if bad or n == 0 else 0)


if __name__ == "__main__":
    main()
