# Project instructions for Codex and contributors

- Build an original, local-first HDL lab runner. Reuse mature open-source simulation tools instead of implementing a simulator.
- First priority: a tested release with genuine reproducible use cases.
- Do not copy proprietary course exercises, exams, solutions, or existing websites.
- Keep example source files and testbenches original or clearly licensed and attributed.
- Python >=3.10, minimal dependencies, no API key required for the core workflow.
- Run relevant tests after changes and report skipped simulator tests accurately.
- Prefer small, reviewed PRs and meaningful commits. Never create artificial GitHub activity.
- Preserve exit status semantics, keep the CLI documented, and treat untrusted HDL execution as unsafe without isolation.
- Do not add a hosted runner, AI service, paid dependency, or public publishing step without owner approval.
- Do not claim a working feature before verifying its behavior.
- Before release, verify the exact candidate against the CI matrix and privacy checklist. Do not publish or claim usage without evidence. Future commits must use the GitHub-provided no-reply address.
