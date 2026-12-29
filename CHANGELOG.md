# Changelog

## [v0.2.0](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.2.0) — 2026-12-28

- Add an optional bilingual Tk desktop with asynchronous execution, discovery, tool checks, JSON and waveform viewing through external GTKWave.
- Add the full adder, mux4, shift register, clock divider and PWM labs with self-checks, real traces, exercises and bilingual lessons.
- Add community templates, contribution guidance, reproducible demos and isolated experimental macOS CI.
- Keep CLI syntax, JSON v1, exit codes and trusted-local execution requirements unchanged.
- [Release notes](docs/RELEASE-0.2.0.md) · [Trial guide](docs/TRIAL.md)

## [v0.1.0](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.1.0)

### Added

- Local Icarus runner for trusted Verilog labs, with `doctor`, manifest
  validation, per-stage timeouts and separate setup and test failures.
- Self-checking half-adder, synchronous counter and overlapping 101 detector.
- Optional JSON v1 reports and VCD export to a new local file.
- Windows, macOS and Linux installation guides and clean wheel checks for
  Python 3.10 and 3.14. The wheel declares MIT and includes the license text.
  The source distribution also contains the examples, docs and validation script.
- A wheel-first walkthrough, release assets with SHA-256 checksums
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
