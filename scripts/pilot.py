"""Pilot runs used only to debug the harness before the freeze. Output: results/pilot/ (never scored)."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent))
from pathlib import Path
import acb.run as r
orig = r.one
r.one = lambda cfg, t, k, out_root, force: orig(cfg, t, k, Path(__file__).resolve().parent.parent / "results" / "pilot", force)
r.main()
