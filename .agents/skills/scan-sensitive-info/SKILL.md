---
name: scan-sensitive-info
description: "Use for privacy reviews of diffs, history, screenshots, logs or distribution archives before sharing. Skip for unrelated debugging or general functional checks."
---

# Scan Sensitive Info

1. Identify the review scope and SHA. Include pending additions and staged files when reviewing a working tree. Do not read unrelated personal files or send material to external scanners.
2. Inspect .github/scripts/history_review.py and run `python .github/scripts/history_review.py` from a trusted checkout. Check for shallow history and report coverage. Treat counts as leads. Verify both author and committer no-reply addresses in the proposed range without printing identities.
3. Review changed text, filenames and requested archive members for credentials, private keys, local user paths, email addresses, classroom data and generated dumps. Inspect archives without executing members. Avoid printing matching lines.
4. Visually inspect in-scope PNGs, SVGs and screenshots including title bars, tooltips and terminal prompts. Check metadata and logs separately. List anything inaccessible or unreviewed.
5. Report redacted categories, safe locations, counts and remediation. Flag suspected live secrets privately for owner rotation. Never rewrite history or publish findings automatically.
