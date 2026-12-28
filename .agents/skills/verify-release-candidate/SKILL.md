---
name: verify-release-candidate
description: "Use for pre-release package builds, install checks or exact candidate verification. Skip for ordinary lab runs, release prose alone and publishing."
---

# Verify Release Candidate

1. Read docs/RELEASE.md and the current workflows. Identify the exact SHA and check version, changelog, license and example provenance. Use an isolated clean checkout with trusted sources and Icarus available.
2. For a new build run `python -m build` then `python scripts/check_candidate.py`. For supplied artifacts keep the originals and compare both SHA-256 digests against the trusted run summary before execution. Do not regenerate missing evidence.
3. Run `python scripts/check_candidate.py --verify`, `python scripts/check_wheel.py`, then verify again. Record the wheel and sdist filenames, hashes, archive contents audit, installed tests, simulation results and skips.
4. In disposable environments check clean installation and upgrade from the verified previous wheel. Exercise legacy doctor and run commands, JSON v1 and exit codes outside the checkout. Uninstall with `python -m pip uninstall -y hdl-labkit` only in that disposable environment and confirm package and launchers are gone.
5. Collect $run-gui-check and $scan-sensitive-info evidence. Match CI jobs to the exact candidate, separating experimental results. Report blockers, missing artifacts or unverified platforms. Stop before tagging, uploading or publishing.
