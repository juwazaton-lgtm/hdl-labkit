# Development roadmap

## Product hypothesis
Students and educators need a portable, course-independent way to run and diagnose their own small HDL labs using a standard workflow. Existing simulators and verification frameworks remain the execution foundation.

Validate before expanding:
- Ask 5–10 students/educators how they currently set up labs and diagnose failures.
- Measure time from fresh checkout to first passing simulation.
- Ask 3 external testers to reproduce one lab and report friction.

## v0.1 acceptance criteria
- Real Icarus simulation passes on CI; deliberately broken DUT and failed compilation are detected.
- Config validation, tool discovery, failure handling, and timeouts covered by tests.
- 3–5 original lab examples, including a sequential example.
- JSON result format with a documented version and exit-code contract.
- Clear supported-platform matrix; installation instructions actually tested.
- English and Chinese getting-started documentation.
- MIT license and attribution documented.

## Current coverage

- [Eight labs](../examples/README.md) include the [half-adder](../examples/half_adder/), [synchronous counter](../examples/counter/README.md) and [101 sequence detector](../examples/fsm/README.md).
- All eight examples support [opt-in VCD export](GUIDE.md#export-a-vcd-waveform) for the [built-in viewer](GUI.md#built-in-viewer) and GTKWave.
- The runner supports [JSON results v1](GUIDE.md#json-results-schema-version-1) via `run --json`. The test suite covers successful runs, compilation and simulation failures, missing tools, and timeouts.
- [Installation guides](../README.md#quick-start) cover Windows and Ubuntu. macOS is experimental and unverified. The CI matrix checks clean installs of the same CI-built wheel with real Icarus on Python 3.10 and 3.14. Review the [release checklist](RELEASE.md) before any release decision.

## Later
- Evaluate existing waveform viewers for browser use.
- Known diagnostic categories, with deterministic, actionable explanations; no mandatory AI.
- Reusable CI action and educator-facing template.
- Consider cocotb backend only after actual requests.
- Security review before any untrusted-code execution or web service.

## Open questions
1. Collect voluntary [first-run feedback](FEEDBACK.md) and label related issues.
2. Check license notices and author attribution before release.

## Adoption and maintenance
Use feedback from willing testers, documented external integrations, issues, releases and actual fixes. Never buy stars or fabricate activity, downloads, contributors or reviews. Stars alone are not evidence of usage.
