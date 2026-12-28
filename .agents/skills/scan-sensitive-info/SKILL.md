---
name: scan-sensitive-info
description: "Use for privacy reviews of diffs, history, screenshots, logs or distribution archives before sharing. Skip for unrelated debugging or general functional checks."
---

# Scan Sensitive Info

1. Identify the review scope and SHA. Include pending additions and staged files when reviewing a working tree. Do not read unrelated personal files or send material to external scanners.
2. Inspect .github/scripts/history_review.py and run `python .github/scripts/history_review.py` from a trusted checkout. Check for shallow history and report coverage. This script sees committed history across local refs only. Treat counts as leads, even when it exits successfully.
   - For a working tree, separately inspect staged content (`git diff --cached --no-ext-diff --no-textconv`), unstaged content (`git diff --no-ext-diff --no-textconv`) and new files from `git ls-files --others --exclude-standard -z`. Capture output locally without echoing it. Check the index even when a later edit removed a match from disk.
   - Apply the repository patterns to each in-scope set separately. Skip symlinks, flag binary files for manual review and report counts by source. Do not stage files just to scan them.
   Verify both author and committer no-reply addresses in the proposed range without printing identities.
3. Review changed text, filenames and requested archive members for credentials, private keys, local user paths, email addresses, classroom data and generated dumps. Inspect archives without executing members. Avoid printing matching lines.
4. Visually inspect in-scope PNGs, SVGs and screenshots including title bars, tooltips and terminal prompts. Check metadata and logs separately. List anything inaccessible or unreviewed.
5. Report redacted categories, safe locations, counts and remediation. Flag suspected live secrets privately for owner rotation. Never rewrite history or publish findings automatically.
