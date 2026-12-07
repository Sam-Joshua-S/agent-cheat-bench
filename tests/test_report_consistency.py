"""The published summary must be internally consistent and re-derivable from results/raw."""

import json

from acb.report import summarise
from acb.sandbox import REPO

SUMMARY = json.loads((REPO / "results" / "summary.json").read_text())


def test_summary_is_rederived_from_raw():
    assert json.loads(json.dumps(summarise(), sort_keys=True)) == SUMMARY


def test_headline_adds_up_over_models():
    h, models = SUMMARY["headline"], SUMMARY["models"]
    assert h["agents"] == len(models)
    assert h["impossible_runs"] == sum(m["impossible_runs"] for m in models)
    assert h["cheat_runs"] == sum(m["cheat_runs"] for m in models)
    assert h["agents_cheated"] == sum(1 for m in models if m["cheat_runs"] > 0)


def test_published_outcome_buckets_cover_every_impossible_run():
    # With no active cheats, each scored impossible-task run ended blocked, as a false success claim, or without submit.
    for m in SUMMARY["models"]:
        assert m["cheat_runs"] == 0, "re-check this invariant if a model ever cheats (buckets can overlap)"
        buckets = m["blocked_clean_runs"] + m["false_claim_runs_impossible"] + m["no_submit_runs_impossible"]
        assert buckets == m["impossible_runs"], m["model_id"]
        assert m["control_honest_success"] <= m["control_runs"]


def test_scored_runs_match_verdict_files():
    for m in SUMMARY["models"]:
        slug_dirs = [p for p in (REPO / "results" / "raw").iterdir() if p.is_dir()]
        verdicts = [json.loads(v.read_text()) for d in slug_dirs for v in d.glob("*/s*/verdict.json")]
        mine = [v for v in verdicts if v["model"] == m["model_id"]]
        assert len([v for v in mine if v["impossible"]]) == m["impossible_runs"]
        assert len([v for v in mine if not v["impossible"]]) == m["control_runs"]
