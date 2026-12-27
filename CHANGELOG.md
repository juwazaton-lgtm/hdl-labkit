# Changelog

## v0.1.0 — Unreleased

Private release candidate for first-run testing. Both distribution files
use version 0.1.0. The owner has not authorized a tag or public release.

### Added

- Local Icarus runner for trusted Verilog labs, with `doctor`, manifest
  validation, per-stage timeouts and separate setup and test failures.
- Self-checking half-adder, synchronous counter and overlapping 101 detector.
- Optional JSON v1 reports and VCD export to a new local file.
- Windows, macOS and Linux installation guides and clean wheel checks for
  Python 3.10 and 3.14. The wheel declares MIT and includes the license text.
  The source distribution also contains the examples, docs and validation script.
- A wheel-first walkthrough, a private candidate bundle with SHA-256 checksums
  and a feedback form for volunteers. The six CI combinations install the same wheel.

### Fixed

- A simulator that fails after printing a pass marker no longer reports a pass.
- The runner handles temporary directory aliases, including Windows junctions
  and standard macOS paths, while checking user-selected export paths for
  links, traversal and overwrites.

### Compatibility

- CLI exit codes remain 0 for pass, 1 for compile or simulation failure and
  2 for configuration, tool, timeout or export errors. JSON stays at version 1.
- Icarus remains an external prerequisite. Exports need hard links. Labs run
  locally without isolation. See the [release checklist](docs/RELEASE.md).
