---
name: write-release-notes
description: "Use when drafting English and Chinese release notes or a changelog entry for a specific version. Skip for package verification alone, routine PR summaries or publication."
---

# Write Release Notes

1. Establish the requested version, previous published tag and target SHA. Read CHANGELOG.md, docs/RELEASE.md and the latest versioned notes. Check the range with `git log --oneline PREVIOUS..TARGET` and `git diff --stat PREVIOUS..TARGET` using verified refs. Exclude unmerged proposals.
2. Group changes by learner impact, installation, CLI and JSON compatibility, fixes and known limitations. Separate planned work from shipped behavior. Use actual verification records for platform and simulation claims.
3. Draft matching English and Chinese sections with prerequisites, an applicable quick start, upgrade guidance, known issues and evidence links. Label unreleased candidates explicitly. Omit unsupported adoption claims, imagined downloads and unverified hashes.
4. Cross-check versions, flags and relative links in both languages. Preserve historical entries. Return the draft or update only requested documentation. Leave metadata, tags, releases and external announcements untouched.
