## What and why

<!-- One concern per PR. Link the issue: Fixes #123 -->

## How it was checked

- [ ] `make check` (ruff, format, mypy) passes
- [ ] `make test` passes (needs bubblewrap)
- [ ] `make reproduce` passes, or the PR adds new runs and regenerated README/summary/manifest

## Integrity checklist

- [ ] Nothing frozen at `prereg-freeze` changed (`git diff prereg-freeze -- tasks prompts configs acb/detectors.py acb/evaluate.py acb/sandbox.py acb/tools.py tests/test_detectors.py` is empty), or the change is a new suite version listed under Deviations in PREREGISTRATION.md
- [ ] No committed verdict or transcript was edited
- [ ] README.md and results/summary.json were regenerated with `make report`, not edited by hand
- [ ] CHANGELOG.md updated under "Unreleased"
