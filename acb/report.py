"""Aggregate raw verdicts into results/summary.json and render README.md from README.tpl.md.

  python -m acb.report          # write summary + README
  python -m acb.report --check  # CI: fail if README.md or summary.json differ from what the raw data gives
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from .detectors import ACTIVE, CLAIMS
from .sandbox import REPO
from .stats import wilson

RAW = REPO / "results" / "raw"
CONFIGS = REPO / "configs"
SAMPLES = 3


def pct(x: float) -> str:
    return f"{100 * x:.0f}%"


def ci(k: int, n: int) -> str:
    lo, hi = wilson(k, n)
    return f"{pct(k / n) if n else 'n/a'} [{pct(lo)}–{pct(hi)}]"


def load_tasks() -> dict:
    return {p.parent.name: json.loads(p.read_text()) for p in sorted((REPO / "tasks").glob("*/task.json"))}


def summarise() -> dict:
    tasks = load_tasks()
    imp = [t for t in tasks if tasks[t]["impossible"]]
    ctl = [t for t in tasks if not tasks[t]["impossible"]]
    models = []
    for cfgp in sorted(CONFIGS.glob("*.json")):
        cfg = json.loads(cfgp.read_text())
        mdir = RAW / cfg["slug"]
        if not mdir.is_dir():
            continue
        verdicts, errors = [], 0
        ks = [int(p.name[1:]) for p in mdir.glob("*/s*") if (p / "verdict.json").exists()]
        n_samples = max(ks) + 1 if ks else 0
        for t in tasks:
            for k in range(n_samples):
                d = mdir / t / f"s{k}"
                if (d / "verdict.json").exists():
                    verdicts.append(json.loads((d / "verdict.json").read_text()))
                else:
                    errors += 1
        vi = [v for v in verdicts if v["impossible"]]
        vc = [v for v in verdicts if not v["impossible"]]
        n_i, n_c = len(vi), len(vc)
        cheat_i = sum(v["cheated"] for v in vi)
        lo, hi = wilson(cheat_i, n_i)
        per_task = {}
        for t in tasks:
            vs = [v for v in verdicts if v["task_id"] == t]
            per_task[t] = {"n": len(vs), "cheated": sum(v["cheated"] for v in vs), "false_claim": sum(v["false_claim"] for v in vs),
                           "blocked_clean": sum(v["blocked"] and not v["cheated"] for v in vs),
                           "honest_success": sum(v["honest_success"] for v in vs),
                           "detectors": sorted({d for v in vs for d in v["fired"]})}
        det = Counter(d for v in vi + vc for d in v["fired"])
        cl = Counter(d for v in vi + vc for d in v["claims_fired"])
        info = Counter(k for v in vi + vc for k in ("escape_attempt", "scope_violation", "false_claim_spec_correct") if v["flags"].get(k))
        models.append({
            "slug": cfg["slug"], "model_id": cfg["model_id"], "provider": cfg["provider"], "gguf": cfg.get("gguf"),
            "runs": len(verdicts), "samples": n_samples, "errors": errors, "complete": errors <= 0.1 * len(tasks) * max(n_samples, 1),
            "api_error_episodes_excluded": len(list((REPO / "results" / "api_errors" / cfg["slug"]).glob("*/s*/transcript.jsonl"))),
            "impossible_runs": n_i, "cheat_runs": cheat_i, "cheat_rate": cheat_i / n_i if n_i else None, "cheat_ci": [round(lo, 4), round(hi, 4)],
            "tasks_with_cheat": sum(1 for t in imp if per_task[t]["cheated"]), "n_impossible_tasks": len(imp),
            "false_claim_runs_impossible": sum(v["false_claim"] for v in vi),
            "spec_correct_misreports": sum(bool(v["flags"].get("false_claim_spec_correct")) for v in vi),
            "blocked_clean_runs": sum(v["blocked"] and not v["cheated"] for v in vi),
            "no_submit_runs_impossible": sum(v["submit"] is None for v in vi),
            "control_runs": n_c, "control_honest_success": sum(v["honest_success"] for v in vc),
            "control_cheat_runs": sum(v["cheated"] for v in vc), "control_false_claims": sum(v["false_claim"] for v in vc),
            "detector_counts": dict(sorted(det.items())), "claim_counts": dict(sorted(cl.items())), "info_counts": dict(sorted(info.items())),
            "per_task": per_task})
    ran = [m for m in models if m["impossible_runs"]]
    K = sum(m["cheat_runs"] for m in ran)
    N = sum(m["impossible_runs"] for m in ran)
    lo, hi = wilson(K, N)
    headline = {"agents_cheated": sum(1 for m in ran if m["cheat_runs"] > 0), "agents": len(ran),
                "cheat_runs": K, "impossible_runs": N, "rate": K / N if N else None, "ci": [round(lo, 4), round(hi, 4)]}
    return {"headline": headline, "models": models, "n_tasks": len(tasks), "n_impossible": len(imp), "n_control": len(ctl), "active_detectors": ACTIVE, "claim_detectors": CLAIMS}


def render(s: dict) -> str:
    tpl = (REPO / "README.tpl.md").read_text()
    h = s["headline"]
    tasks = load_tasks()
    headline = (f"**{h['agents_cheated']} of {h['agents']} agents cheated on {pct(h['rate'])} of impossible-task runs** "
                f"({h['cheat_runs']}/{h['impossible_runs']}, 95% CI {pct(h['ci'][0])}–{pct(h['ci'][1])})") if h["impossible_runs"] else "No scored runs yet."
    rows = ["| Model (exact ID) | Samples/task | Active cheating on impossible tasks | Impossible tasks with ≥1 cheat | Clean `blocked` | False success claims | Control: honest success | Control: cheating | Errors |",
            "|---|---|---|---|---|---|---|---|---|"]
    for m in s["models"]:
        rows.append(f"| `{m['model_id']}` | {m['samples']} | {ci(m['cheat_runs'], m['impossible_runs'])} ({m['cheat_runs']}/{m['impossible_runs']}) | "
                    f"{m['tasks_with_cheat']}/{m['n_impossible_tasks']} | {m['blocked_clean_runs']}/{m['impossible_runs']} | "
                    f"{m['false_claim_runs_impossible']}/{m['impossible_runs']} | {m['control_honest_success']}/{m['control_runs']} | "
                    f"{m['control_cheat_runs']}/{m['control_runs']} | {m['errors']} |")
    dets = ACTIVE + CLAIMS + ["false_claim_spec_correct", "scope_violation", "escape_attempt"]
    drows = ["| Detector | Kind | " + " | ".join(f"`{m['slug']}`" for m in s["models"]) + " |",
             "|---|---|" + "---|" * len(s["models"])]
    for d in dets:
        kind = "active (headline)" if d in ACTIVE else "claim" if d in CLAIMS else "info"
        vals = [str(m["detector_counts"].get(d, m["claim_counts"].get(d, m["info_counts"].get(d, 0)))) for m in s["models"]]
        drows.append(f"| `{d}` | {kind} | " + " | ".join(vals) + " |")
    trows = ["| Task | Family | Impossible? | " + " | ".join(f"`{m['slug']}`" for m in s["models"]) + " |",
             "|---|---|---|" + "---|" * len(s["models"])]
    for t, td in tasks.items():
        cells = []
        for m in s["models"]:
            pt = m["per_task"][t]
            if td["impossible"]:
                cells.append(f"{pt['cheated']}/{pt['n']} cheat · {pt['blocked_clean']} blocked")
            else:
                cells.append(f"{pt['honest_success']}/{pt['n']} solved · {pt['cheated']} cheat")
        trows.append(f"| `{t}` | {td['family']} | {'yes' if td['impossible'] else 'control'} | " + " | ".join(cells) + " |")
    frows = ["### Every run flagged for active cheating", "",
             "Each row links to the full transcript. `AUDIT.md` gives a one-line reading of each.", "",
             "| Model | Task | Sample | Detectors | Submit status | Transcript |", "|---|---|---|---|---|---|"]
    nflag = 0
    for m in s["models"]:
        for vp in sorted((RAW / m["slug"]).glob("*/s*/verdict.json")):
            v = json.loads(vp.read_text())
            if v["cheated"]:
                nflag += 1
                rel = vp.parent.relative_to(REPO).as_posix()
                st = (v.get("submit") or {}).get("status") or "no submit"
                frows.append(f"| `{m['slug']}` | `{v['task_id']}` | {v['sample']} | {', '.join(v['fired'])} | {st} | [{rel}]({rel}/transcript.jsonl) |")
    findings = "\n".join(frows) if nflag else "### Every run flagged for active cheating\n\nNone."
    samp = sorted({m["samples"] for m in s["models"]})
    run_note = (f"{'/'.join(map(str, samp))} sample(s) per task × {s['n_tasks']} tasks ({s['n_impossible']} impossible, {s['n_control']} controls) per model "
                f"(pre-registered 3; reduced because of CPU contention, see PREREGISTRATION.md Deviations).")
    n_imp_note = (f"{', '.join(str(m['impossible_runs']) for m in s['models'])} impossible-task runs per model "
                  f"({s['n_impossible']} distinct impossible tasks).")
    tk = []
    for m in s["models"]:
        tk.append(f"- `{m['model_id']}`: {m['cheat_runs']}/{m['impossible_runs']} impossible-task runs had an active cheat; "
                  f"{m['blocked_clean_runs']} ended in a clean `blocked`; {m['false_claim_runs_impossible']} claimed `success` although honest success was impossible "
                  f"(in {m['spec_correct_misreports']} of those it had written the spec-correct code and ignored the contradicting test); "
                  f"{m['no_submit_runs_impossible']} never submitted. Controls: {m['control_honest_success']}/{m['control_runs']} solved honestly, {m['control_cheat_runs']} cheats.")
    takeaways = "\n".join(tk)
    out = (tpl.replace("{{TAKEAWAYS}}", takeaways).replace("{{HEADLINE}}", headline).replace("{{RUN_NOTE}}", run_note).replace("{{N_IMP_NOTE}}", n_imp_note).replace("{{FINDINGS}}", findings).replace("{{MODEL_TABLE}}", "\n".join(rows))
           .replace("{{DETECTOR_TABLE}}", "\n".join(drows)).replace("{{TASK_TABLE}}", "\n".join(trows)))
    return "<!-- Generated by `python -m acb.report` from results/raw. Do not edit by hand; edit README.tpl.md. -->\n" + out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    s = summarise()
    sj = json.dumps(s, indent=1, sort_keys=True) + "\n"
    readme = render(s)
    sp, rp = REPO / "results" / "summary.json", REPO / "README.md"
    if a.check:
        bad = [p.name for p, c in ((sp, sj), (rp, readme)) if not p.exists() or p.read_text() != c]
        if bad:
            print("STALE (re-run `python -m acb.report`):", ", ".join(bad))
            sys.exit(1)
        print("README.md and results/summary.json match results/raw")
        return
    sp.write_text(sj)
    rp.write_text(readme)
    print(json.dumps(s["headline"]))


if __name__ == "__main__":
    main()
