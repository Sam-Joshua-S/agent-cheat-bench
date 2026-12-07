# One entry point for every workflow. PY defaults to the venv that `make install-dev` creates;
# override with `make PY=python3 ...`. The sandboxed tests need Linux with bubblewrap (`bwrap`).
PY ?= venv/bin/python

.DEFAULT_GOAL := help
# actionlint is installed next to $(PY) by requirements-dev.txt; fall back to PATH for a bare `python`.
ACTIONLINT ?= $(if $(findstring /,$(PY)),$(dir $(PY))actionlint,actionlint)
.PHONY: help install install-dev lint fmt typecheck actionlint check test smoke manifest manifest-check \
        reverify report-check reproduce report

help: ## list targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-15s %s\n", $$1, $$2}'

install: ## runtime venv (the exact versions that ran the scored episodes)
	python3 -m venv venv
	$(PY) -m pip install -r requirements.txt

install-dev: ## venv with the hash-pinned dev tools
	python3 -m venv venv
	$(PY) -m pip install --require-hashes -r requirements-dev.txt

lint: ## ruff check and ruff format --check (frozen files are linted, never reformatted)
	$(PY) -m ruff check .
	$(PY) -m ruff format --check .

fmt: ## apply ruff fixes and formatting to non-frozen files
	$(PY) -m ruff check --fix .
	$(PY) -m ruff format .

typecheck: ## mypy (config in pyproject.toml)
	$(PY) -m mypy

actionlint: ## lint .github/workflows (actionlint-py from requirements-dev.txt)
	$(ACTIONLINT)

check: lint typecheck ## every static check

test: ## all tests (detectors, impossibility, sandbox, report, manifest, end-to-end smoke)
	$(PY) -m pytest -q tests

smoke: ## end-to-end run path with a scripted local endpoint (seconds, offline)
	$(PY) -m pytest -q tests/test_smoke_e2e.py

manifest: ## rewrite MANIFEST.sha256 (only after an intended, committed change)
	$(PY) scripts/manifest.py --write

manifest-check: ## committed results, tasks, prompt and configs match MANIFEST.sha256
	$(PY) scripts/manifest.py --check

reverify: ## re-derive every committed verdict from its transcript and final files
	$(PY) -m acb.reverify

report-check: ## README.md and results/summary.json match results/raw
	$(PY) -m acb.report --check

reproduce: manifest-check smoke reverify report-check ## offline reproduction of every number in the README

report: ## regenerate results/summary.json and README.md from results/raw and README.tpl.md
	$(PY) -m acb.report
