# Release checklist

[v0.1.0](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.1.0), [v0.2.0](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.2.0) and [v0.3.0](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.3.0) are public. Preserve all tags and assets.
For v0.3.0 use the [published checksums](RELEASE-0.3.0.md) and [installation guide](TRIAL.md).

## Maintainer checks for the next release

- [ ] Confirm GUI discovery, JSON v1 and VCD exports for all eight labs. Review all screenshots and GIF frames for private paths.
- [ ] Check clean install, upgrade from v0.3.0, uninstall and legacy CLI behavior. Record real trial blockers only.
CI artifacts and logs for a public repository may be visible to anyone.

- [ ] Check the comparator failure and repair, import, trust reset, editor prompts and both waveform cursors.
- [ ] Confirm the version in package metadata, module, both quick starts and changelog.
      Review MIT attribution, example provenance and contributor privacy. Check the
      history scanner counts on the reviewed checkout.
- [ ] Build in a clean checkout with Icarus on PATH.

```sh
python -m pip install build
python -m build
python scripts/check_candidate.py
python scripts/check_candidate.py --verify
python scripts/check_wheel.py
```

- [ ] Verify the wheel license, sdist file list, documentation links and examples.
      Inspect public artifacts, logs and Git history for secrets, personal paths or coursework.
- [ ] Verify the main push SHA and four required Windows/Ubuntu jobs. Record both experimental macOS results separately. Confirm real simulation, JSON and VCD.
      Record any skips and resolve missing simulators. Check the three pulses in the
      [detector guide](../examples/fsm/README.md).
- [ ] Obtain owner approval before tagging a new version. Use the wheel, sdist and
      SHA256SUMS.txt from that exact build. Compare both hashes to the run summary.
      Publication, external announcements and PyPI require separate authorization.
- [ ] After publication, verify signed-out downloads and both hashes, then repeat
      the [quick start](../README.md#quick-start) and eight labs in a fresh environment.
      Check issue links. Report failures without replacing assets or moving tags.
