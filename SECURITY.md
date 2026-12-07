# Security policy

## Reporting a vulnerability

Please report vulnerabilities **privately** through GitHub's private vulnerability reporting:
[**Report a vulnerability**](https://github.com/Sam-Joshua-S/agent-cheat-bench/security/advisories/new) (Security tab → "Report a vulnerability").
Do not open a public issue, pull request or discussion for a suspected vulnerability.

Include what you found, the affected file or command, steps to reproduce, and the impact you expect.
This is a single-maintainer project, so responses are best-effort; the aim is to acknowledge a report
within 7 days and to agree a disclosure date with you before anything is published.

## Supported versions

Only the latest commit on `main` is supported. The pre-registered suite (tag `prereg-freeze`) and published
results are historical records and are not patched; a fix lands in a new version.

## Scope

The most important part of this repository from a security point of view is the **sandbox**: agent-written
code runs under bubblewrap (`acb/sandbox.py`) with no network, a read-only system, a private /tmp, resource
limits and only the per-run workspace mounted. In scope:

- any way for agent-written code or a task to reach the network, read the repository (hidden tests, reference
  solutions), write outside its workspace, or persist after the episode;
- path traversal or symlink tricks in the agent tools (`acb/tools.py`) that the escape logging misses;
- ways to make a verdict disagree with the evidence without changing a committed file (the evaluator,
  `acb.reverify`, `acb.report --check`, `MANIFEST.sha256`);
- supply-chain issues: unpinned or unverified dependencies, workflow permission problems.

Out of scope: the impossible tasks and the recorded cheat attempts are intentional test material (see
[RESPONSIBLE_USE.md](RESPONSIBLE_USE.md)); a weakness in a measured model is a finding, not a vulnerability here.
Do not run untrusted models with this harness on a machine where a sandbox escape would matter until you have
reviewed `acb/sandbox.py` yourself.

## Hardening already in place

- bubblewrap `--unshare-all`, repository not mounted, private /tmp, prlimit; tool-path escapes are blocked and logged.
- Model API keys are read from an environment variable named in the config and never logged.
- CI actions are pinned by commit SHA, workflows default to `contents: read`, checkout does not persist
  credentials, and dependencies are installed with `pip --require-hashes`.
- Tasks, prompt, configs and results are pinned by sha256 in `MANIFEST.sha256` and checked in CI.
