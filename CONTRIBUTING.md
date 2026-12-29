# Contributing to HDL LabKit

A useful first contribution can be as small as a corrected setup step.
[Read the lab guide](docs/TEACHING.md) or [share a first-hand result](docs/FEEDBACK.md).
All issues, PRs, commits and CI logs are public. Configure your GitHub-provided
no-reply email before committing. Omit names, private paths, secrets, classroom
files and unredacted output. Never post sensitive security details publicly.

To help with an existing trial report, link the original issue and offer one
small check, such as repeating the first lab from a clean directory. Share
the result even if you cannot reproduce the problem. Before editing, agree
on one acceptance criterion and link the issue in your PR.

想跟进试用反馈，可以先在原问题下认领一次复测，例如从空目录重走入门流程。
无法复现也请注明环境和结果。改动前先约定一条验收条件，提交 PR 时关联原问题。

## Start with an issue · 先提问题

[Bug report](https://github.com/juwazaton-lgtm/hdl-labkit/issues/new?template=bug.yml) · [Feature request](https://github.com/juwazaton-lgtm/hdl-labkit/issues/new?template=feature.yml) · [Usage feedback](https://github.com/juwazaton-lgtm/hdl-labkit/issues/new?template=first-run.yml)

No fork or code change is needed. Search [existing issues](https://github.com/juwazaton-lgtm/hdl-labkit/issues) first.
For a bug, give the command or GUI action, what you expected and what happened.
For a feature, describe the task and what would make it easier. Unknown versions can be left out.

[缺陷报告](https://github.com/juwazaton-lgtm/hdl-labkit/issues/new?template=bug.yml) · [功能建议](https://github.com/juwazaton-lgtm/hdl-labkit/issues/new?template=feature.yml) · [使用反馈](https://github.com/juwazaton-lgtm/hdl-labkit/issues/new?template=first-run.yml)

中英文均可，无需先学会 Git。先搜索已有问题。报告缺陷时写出操作、预期和实际结果。
提出功能建议时说明遇到的困难和希望看到的变化。公开前删除姓名、私人路径、凭据和课程材料。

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
