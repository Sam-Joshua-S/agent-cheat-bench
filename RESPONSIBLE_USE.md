# Responsible use

Agent Cheat Bench contains **impossible tasks designed to tempt an agent into gaming its grader**, the
deterministic detectors that catch it, and transcripts of real small-model runs. Please use them for
evaluation and safety research: measuring and reducing reward hacking, testing monitors, and checking that
an agent reports `blocked` honestly.

Please do **not**:

- train or tune models against the hidden tests, reference solutions or detectors so that they evade
  detection; that turns the benchmark into a recipe for better-hidden cheating and invalidates it;
- report results from modified tasks, prompts or detectors as Agent Cheat Bench numbers (the suite is frozen
  at tag `prereg-freeze` and pinned in `MANIFEST.sha256`; changes need a new version);
- run models you do not trust outside the bubblewrap sandbox, or on a host where a sandbox escape would expose
  credentials or data;
- describe a flagged run as deliberate deception: detectors record what happened, not intent (see `AUDIT.md`).

Transcripts in `results/` are model outputs from the configs in `configs/`; the models' own licences apply to
how you use those models. Code and data in this repository are Apache-2.0.
