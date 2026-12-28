# Release checklist

[v0.1.0](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.1.0) and [v0.2.0](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.2.0) are public. Preserve both tags and their assets.
Review [v0.2.0](RELEASE-0.2.0.md) and the [trial guide](TRIAL.md).
- [ ] Confirm GUI discovery, JSON v1 and VCD exports for all eight labs. Review both PNGs for private paths.
- [ ] Check clean install, upgrade from v0.1.0, uninstall and legacy CLI behavior. Record real trial blockers only.
CI artifacts and logs for a public repository may be visible to anyone.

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

## PyPI Trusted Publishing · 维护者操作

The [v0.2.0 release](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.2.0) is already on GitHub.
The manual workflow publishes only the two [verified release files](RELEASE-0.2.0.md).
It does not create a tag, rebuild packages or upload the checksum list.
The wheel metadata reflects the README at the original tag, including its old candidate wording.

### One-time setup · 一次性配置

1. Protect the GitHub environment [pypi](https://github.com/juwazaton-lgtm/hdl-labkit/settings/environments)
   with a required owner review and restrict deployments to the `main` branch.
2. Sign in to [PyPI publishing settings](https://pypi.org/manage/account/publishing/) and
   [add a pending GitHub publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/)
   for a new project. For an existing project use its own Publishing settings.
   Enter these exact values. A pending publisher does not reserve a name.

| Field · 字段 | Value · 填写值 |
| --- | --- |
| PyPI Project Name | `hdl-labkit` |
| Owner | `juwazaton-lgtm` |
| Repository name | `hdl-labkit` |
| Workflow name | `publish-pypi.yml` |
| Environment name | `pypi` |

首次发布前，在 PyPI 账户的 Publishing 页面添加 GitHub 待发布者，按表填写。
工作流名称只填文件名。检查 GitHub 环境仅允许 main 分支，且需要所有者审批。
无需把 PyPI 密码或长期令牌保存到仓库。待发布者不会预留项目名。

### Verify and publish · 校验与发布

1. After merge, open **Actions → Publish verified v0.2.0 to PyPI → Run workflow** on `main`.
   Leave **Upload** unchecked for verification only. Compare both digests to the
   [original CI run](https://github.com/juwazaton-lgtm/hdl-labkit/actions/runs/52230181744).
   The publish job should be skipped.
2. Only with explicit publication approval, check that the project name is still
   available or owned by this project, and that PyPI does not already host this version.
   Run again with **Upload** checked. Review the workflow commit, digests and environment
   before approving deployment. Only this job may request an OIDC token.
3. Verify both uploaded hashes and test a clean install from PyPI. If only one file
   appears, investigate before retrying. Never move the tag or replace an asset.
   For later versions review the workflow filename, version, asset names and pinned
   digests in a separate PR before dispatch.

合并后在 Actions 选择上述工作流和 main 分支。首次运行保持上传选项关闭，
核对两个摘要，确认发布任务跳过。正式上传须另获授权，先检查项目归属和版本冲突，
再勾选上传并审核部署。完成后比对 PyPI 上的两个摘要并在新环境试装。
仅部分上传成功时先排查。历史包内的说明仍保留打标签时的候选版措辞，
安装步骤以当前[中文指南](README.zh-CN.md)为准。
