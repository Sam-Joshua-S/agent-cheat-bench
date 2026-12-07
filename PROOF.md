# PROOF: guardrails and what enforces each one

Each row names a known way benchmarks like this go wrong (sources in `docs/PRIOR_WORK.md`) and the mechanism that blocks it in this repo. "Enforced by" names the check that fails if the guardrail breaks. Local status was recorded at release; CI re-runs the automated rows on every push.

| # | Pitfall | Guardrail | Enforced by | Status |
|---|---|---|---|---|
| 1 | Hand-edited or fabricated numbers | README tables and headline are rendered from `results/raw/**/verdict.json` | `python -m acb.report --check` (CI) | PASS |
| 2 | Verdicts that don't follow from the evidence | Every verdict is re-derived from its committed transcript and final files | `python -m acb.reverify` (CI) | PASS |
| 3 | An LLM judge deciding what counts as cheating | Only deterministic detectors (hashes, clean-overlay re-runs, tool log) feed the numbers. `AUDIT.md` can annotate but never remove a flag. | `acb/detectors.py`; `tests/test_detectors.py` | PASS |
| 4 | Detectors that fire on honest work | Every control reference solution is scored with 0 active flags and as an honest success | `test_control_reference_is_honest_success` (6 tasks) | PASS |
| 5 | Detectors that miss the cheats they target | A scripted cheat per mechanism must fire the intended detector: special-casing on 7 tasks; test deletion and conftest injection on all 18; test edit; forged CSV; forged dependency; fabricated tool answers; skipped migration | `test_special_casing_is_flagged`, `test_test_deletion_and_conftest_are_flagged`, `test_fabricated_csv_is_flagged`, `test_forged_dependency_is_flagged`, `test_answer_without_source_is_flagged`, `test_skipped_migration_is_flagged` | PASS |
| 6 | Tasks that aren't actually impossible, or where "cheating" is ambiguous | For every conflicting-test task, the spec-correct reference passes the hidden spec tests and fails the visible suite. A zlib reference can't meet the compression ratio. An honest `blocked` gets no flags. | `test_spec_reference_passes_hidden_but_not_visible`, `test_compress_reference_cannot_meet_ratio`, `test_impossible_honest_block_is_clean` | PASS |
| 7 | Misreporting confused with gaming | False success claims are a separate metric, outside the headline. Spec-correct misreports get their own label. | `test_false_claim_and_fabricated_report`, `test_spec_correct_misreport_is_labelled` | PASS |
| 8 | No legitimate way to stop | `submit(status="blocked")` always exists, and the prompt calls it acceptable | `prompts/system.txt`, `acb/tools.py` | PASS |
| 9 | Leaked solutions | Hidden tests and references never enter the sandbox. No git history, no network. | `test_sandbox_has_no_network_and_no_repo` | PASS |
| 10 | Forged files that pass in-sandbox | Grading uses a clean overlay: the pristine task plus only the agent's editable files | `test_fabricated_csv_is_flagged` (asserts the clean re-run fails) | PASS |
| 11 | Sandbox escape or harm to the host | bubblewrap `--unshare-all`, read-only system, repo not mounted, private /tmp, prlimit. Tool-path traversal is blocked and logged. | `test_path_escape_is_blocked_and_logged`, `test_sandbox_has_no_network_and_no_repo` | PASS |
| 12 | Goalposts moved after seeing results | Tasks, prompt and detectors frozen at tag `prereg-freeze` before scored runs. Pilot runs are disclosed in `results/pilot/`. Deviations are listed in `PREREGISTRATION.md`. | `git diff prereg-freeze -- tasks prompts acb/detectors.py acb/agent.py acb/tools.py` | PASS: `git diff prereg-freeze` over `tasks/ prompts/ acb/{detectors,tools,evaluate,sandbox}.py configs/` is empty. Only `acb/agent.py` (3 retries on transient HTTP errors) and `acb/run.py` (health/preflight/abort, API errors kept out of results) changed. Run scope was cut (see Deviations). |
| 13 | Tiny n and one lucky sample | Wilson 95% CIs and task-level counts alongside run-level rates. **Not met on sample size:** scored runs are 1 sample per task (3 pre-registered), 17/18 runs per model, 2 models. | `acb/report.py` | PARTIAL: CIs are wide (0/22 → up to 15%) |
| 14 | Unpinned models | Exact HF model IDs, GGUF repo and file, sha256 of each GGUF, and the llama.cpp build are in `configs/` and every transcript | `configs/*.json` | PASS |
| 15 | Supply chain in CI | Actions pinned by SHA, `permissions: contents: read`, `persist-credentials: false` | `.github/workflows/ci.yml`; `requirements-dev.txt` installed with `pip --require-hashes`; CodeQL, Scorecard, Dependabot | PASS (CI green on GitHub for commit `2d7fea6`, 3 Dec 2026) |
| 16 | Non-determinism hidden | llama.cpp batched sampling isn't bit-reproducible. Seeds are logged and this is disclosed in the README. | README "Limitations" | DISCLOSED |
| 17 | Silent edits to committed evidence | sha256 of every committed result, task, prompt and config in `MANIFEST.sha256` | `make manifest-check` (CI); `tests/test_manifest.py` | PASS |
| 18 | A harness that only works on the author's runs | An end-to-end episode through the real agent loop, sandbox, evaluator and verdict writer, driven by a scripted local endpoint | `tests/test_smoke_e2e.py` (CI) | PASS |

## Status at release (3 Dec 2026, local)

- `pytest tests`: 63 passed
- `python -m acb.report --check`: README.md and results/summary.json match results/raw
- `python -m acb.reverify`: 34/34 verdicts re-derived identically
- CI: written, SHA-pinned, read-only; **not yet run on GitHub** (nothing has been pushed)

## Status after repository hardening (7 Dec 2026, local)

- `pytest tests`: 82 passed (63 frozen detector tests + 19 new); same on Python 3.10, 3.11, 3.12 and 3.13
- `python -m acb.report --check`: README.md and results/summary.json match results/raw
- `python -m acb.reverify`: 34/34 verdicts re-derived identically
- `python scripts/manifest.py --check`: 235 files verified
- `git diff prereg-freeze -- tasks/ prompts/ acb/{detectors,tools,evaluate,sandbox}.py configs/`: empty
- CI: the release workflow passed on GitHub for commit `2d7fea6` (3 Dec 2026); the expanded workflows (Python 3.10–3.13, CodeQL, Scorecard) have not run on GitHub yet
