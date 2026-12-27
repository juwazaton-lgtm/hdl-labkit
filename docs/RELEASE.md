# v0.1.0 release checklist

This is a private readiness review. A green run does not authorize a merge,
tag, visibility change, package upload or release. Record evidence against
the exact candidate commit. Repeat checks after any version or code change.

## Prepare the candidate

- [ ] Confirm the intended commit, review the [changelog](../CHANGELOG.md),
      verify attribution for all labs and review the MIT license.
- [ ] Confirm version 0.1.0 in the module, project metadata, wheel, sdist,
      both quick starts and the changelog. Keep the changelog marked unreleased.
- [ ] Start in a fresh checkout with an empty `dist/` and follow the
      [English](../README.md#quick-start) and [Chinese](README.zh-CN.md) guides.

## Reproduce locally

```sh
python -m pip install build
python -m build
python scripts/check_candidate.py
python scripts/check_candidate.py --verify
python scripts/check_wheel.py
```

- [ ] Inspect the sdist for the source, three original labs, docs, tests,
      validation script and LICENSE. Confirm no VCDs, binaries or secrets.
- [ ] Check the wheel metadata, exact MIT license text, declared Python
      requirement, package version and absence of runtime dependencies.
      Retain both artifact names and SHA-256 digests privately.
- [ ] Ensure a clean install passes `pip check`, `doctor`, the full test suite,
      and all three text and JSON runs with real, nonempty VCDs.
- [ ] Confirm failures and timeouts never export a partial dump. Check
      traversal, link, destination race and overwrite regressions.
- [ ] In GTKWave, open the detector trace following the [FSM guide](../examples/fsm/README.md).
      Confirm pulses from 35–45, 55–65 and 165–175 ns. Attach a private
      screenshot to the review evidence or leave this item open.

## Private tester handoff

1. Open the reviewed main commit's Actions run. Check the build job and all six platform
   jobs. Download the private `hdl-labkit-candidate` artifact within 14 days.
2. Compare both files with the SHA-256 values in the build summary and the
   review evidence. Keep the matching `SHA256SUMS.txt`. Local builds can have different
   archive timestamps and digests. Never mix files from separate builds.
3. Test the wheel-first guide in a fresh folder, including unpacking the
   source distribution for the examples. Confirm the CLI reports 0.1.0.
4. Wait for explicit permission before sharing anything outside this review.
   Use the [voluntary feedback form](FEEDBACK.md) for actual testers only.

The audit compares the packaged source with an explicit file list and the
checkout. Review all changes and generated metadata for credentials, private
paths, coursework and unintended content. A file list alone cannot detect
sensitive text inside an allowed file.

## Record the decision

- [ ] Link the exact GitHub Actions run and record OS, architecture, Python,
      Icarus version, test counts and skip reasons for every matrix job.
      Missing simulators block support. Only Windows symlink creation may
      skip for insufficient privileges. The junction test must still pass.
- [ ] Document unresolved platform limitations. Obtain explicit owner approval
      for any release action separately. Leave unchecked items open until verified.

## Public launch gates

These steps belong to the owner. Keep them pending until the relevant
approval is recorded. Recheck whenever the commit or build changes.

### Before changing visibility

- [ ] Review all reachable history, author identities, branches, tags, issue
      and PR discussions, workflow logs and retained artifacts. Review actual
      content in addition to the counts from the history check. Investigate
      any matches privately. Do not paste sensitive data into issues.
- [ ] Confirm redistribution rights for each lab and preserve the MIT notice.
      Icarus and GTKWave are separate tools with their own licenses. Keep
      third-party installers out of the assets.
- [ ] The owner follows the quick start, runs all three labs and decides
      whether to invite volunteers. Collect only opt-in, redacted feedback,
      privately. Resolve reproducible blockers before launch.
- [ ] Confirm the owner approves the public visibility change separately.
      Only then change visibility. Check anonymous access to the README,
      guide, license and issue tracker. Keep pilot responses private.

### Before tagging and publishing

- [ ] Select the exact reviewed main commit. Use the matching successful main push run. Confirm its build and all six jobs passed and that
      no simulator test skipped. Never reuse outputs from an earlier run.
- [ ] Obtain explicit authorization for tagging and publication. Verify
      that `v0.1.0` is unused, create it at that commit and verify its target.
- [ ] Prepare the GitHub release from the reviewed draft. Attach only
      `hdl_labkit-0.1.0-py3-none-any.whl`, `hdl_labkit-0.1.0.tar.gz` and
      `SHA256SUMS.txt` from that run. Include both SHA-256 values in the notes and check them against the build summary.
      Do not substitute GitHub's automatic source archives.
- [ ] Check the English and Chinese quick starts, bug link and support
      instructions. Remove draft labels only after approval. Publish the
      GitHub release only within the approved scope. PyPI requires a
      separate decision.

### After publication

- [ ] As a signed-out visitor, download all three assets and verify both
      hashes. Install the wheel into a fresh environment. Run `doctor`,
      the three labs and a JSON/VCD export following the quick start.
      Confirm a new file opens in GTKWave and existing files are preserved.
- [ ] If a check fails, pause promotion and report the exact commit and
      build to the owner. Do not silently replace assets or move a tag.
- [ ] Only after separate approval, share the reviewed announcements with
      the verified public release link. Record no invented metrics or quotes.
