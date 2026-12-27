# Contributing to HDL LabKit

A useful first contribution can be as small as a corrected setup step.
[Read the lab guide](docs/TEACHING.md) or [share a first-hand result](docs/FEEDBACK.md).
All issues, PRs, commits and CI logs are public. Configure your GitHub-provided
no-reply email before committing. Omit names, private paths, secrets, classroom
files and unredacted output. Never post sensitive security details publicly.

## Pick a first task

These are suggestions. Check [open issues](https://github.com/juwazaton-lgtm/hdl-labkit/issues) and PRs for overlap.
Comment on an existing issue or open a proposal describing the task, your plan
and how you will check it. Wait for a maintainer to confirm scope before a large change.

- **Documentation** · Explain one setup error you reproduced on your OS. Give a command,
  expected result and recovery step. Check the English and Chinese wording.
- **Waveforms** · Add a worked counter timing question. Verify the answer against
  the unmodified VCD, including the edge when reset takes effect.
- **Tests** · Find one uncovered invalid manifest case. Add a minimal original
  fixture and assert the JSON phase and exit code. Show the regression it catches.

## From fork to pull request

1. Fork the repository, clone your fork, then create a branch with
   `git switch -c docs/counter-question`. [Set up Python and Icarus](docs/GUIDE.md#platform-setup).
2. At the root of your clone, activate your environment and run

```sh
python -m pip install -e .
hdl-labkit doctor
hdl-labkit run examples/half_adder/lab.json
python -m unittest discover -s tests -v
```

3. Make one focused change. Keep examples original or document the license and
   attribution. Run only trusted local HDL. Keep generated dumps and packages
   out of Git. If packaging changes, follow the [release checks](docs/RELEASE.md).
4. Repeat the relevant commands, check `git diff --check`, review staged files
   and push to your fork. Open a PR against main. Link the issue, describe what
   changed, report your OS and tool versions, failures and skips. Missing Icarus
   leaves simulation unverified. Ask for help if stuck.

Contributions are under the [MIT license](LICENSE). Preserve the CLI, JSON v1
and exit codes. A maintainer reviews and merges the PR.
