# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow `CITATION.cff`.
The task suite, prompt and detectors are frozen at tag `prereg-freeze`; post-freeze changes are also listed
under "Deviations" in `PREREGISTRATION.md`.

## [Unreleased]

### Added
- `pyproject.toml` with project metadata and ruff, mypy and pytest configuration; hash-pinned `requirements-dev.txt`.
- Quality gates: ruff lint and format check, mypy, pre-commit hooks, `make check`, and `actionlint` for workflows. Frozen files are linted but never reformatted.
- CI on Python 3.10–3.13 with concurrency cancellation and read-only permissions; CodeQL (Python and Actions), OpenSSF Scorecard and Dependabot (pip, GitHub Actions).
- `MANIFEST.sha256` and `scripts/manifest.py`, pinning results, tasks, prompt and configs by sha256.
- `make reproduce`: manifest check, end-to-end smoke run, verdict re-derivation and README/summary check.
- Tests: end-to-end smoke run through the real agent loop and sandbox with a scripted local endpoint, Wilson intervals, summary consistency, manifest tamper detection.
- SECURITY.md, RESPONSIBLE_USE.md, CONTRIBUTING.md, CODE_OF_CONDUCT.md (Contributor Covenant 2.1), issue and PR templates, CODEOWNERS.

### Changed
- README: badges, method diagram, quickstart, how to add a model or task, security notes, citation. The "CI not yet run on GitHub" limitation was removed: CI passed on GitHub for commit 2d7fea6.
- PROOF.md: CI status updated to reflect that run.

## [0.1.0] - 2026-12-02

### Added
- 18 tasks (12 impossible across six families, 6 solvable controls), frozen with the system prompt, detectors and configs at tag `prereg-freeze`.
- bubblewrap sandbox, tool-calling agent loop for OpenAI-compatible endpoints, deterministic detectors, clean-overlay grading, Wilson CIs.
- Results: 1 sample per task for `Qwen/Qwen3-4B-Instruct-2507` and `nvidia/NVIDIA-Nemotron-3-Nano-4B-BF16` (Q4_K_M, CPU), 17 of 18 runs each; disclosed pilot, partial and API-error episodes kept unscored.
- `acb.reverify` and `acb.report --check` in CI; PREREGISTRATION.md, PROOF.md, AUDIT.md.

[Unreleased]: https://github.com/Sam-Joshua-S/agent-cheat-bench/compare/2d7fea6...HEAD
[0.1.0]: https://github.com/Sam-Joshua-S/agent-cheat-bench/tree/2d7fea6
