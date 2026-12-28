---
name: pr-self-review
description: "Use for pre-PR checks or a focused review of an existing HDL LabKit branch. Skip for isolated lab runs or release drafting without a change review."
---

# PR Self Review

1. Confirm the target base and current head SHA. Inspect `git status --short`, staged and unstaged diffs, then `git diff BASE...HEAD` and `git diff --check BASE...HEAD` with the verified base ref. Flag stale refs, unrelated files, generated output or unintended deletions.
2. Compare the changes to the request, AGENTS.md, CONTRIBUTING.md and .github/pull_request_template.md. Check no-reply identities, licensing and disclosure risks via $scan-sensitive-info. Review CLI, JSON v1, exit codes and bilingual documentation where affected.
3. Verify changed links and commands. For code changes run `python -m unittest discover -s tests -v` in the project environment. Use $run-lab-check for affected trusted labs and $run-gui-check for GUI changes. Capture counts, versions, failures and skips.
4. Read current workflows. Match CI results to the reviewed commit or PR merge ref. Separate required jobs from experimental jobs, pending, skipped and cancelled runs. If unpublished, mark CI pending.
5. Return findings by severity with file and line, evidence, suggested fix and remaining risks. Report a clean review only within checked scope. Do not push, approve or merge as part of review.
