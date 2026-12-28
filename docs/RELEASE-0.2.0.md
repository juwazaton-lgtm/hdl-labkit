# HDL LabKit v0.2.0 · Release notes / 正式版发布说明

[GitHub Release](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.2.0) · 2026-12-28 UTC · [e565edb](https://github.com/juwazaton-lgtm/hdl-labkit/commit/e565edbe75946c0dad2cc0776afd3c1c2e225836) · MIT

## What changed · 主要变化

- [Eight labs](../examples/README.md) include five new designs, self-checking testbenches,
  bilingual lessons, exercises and diagrams reproduced from real Icarus traces.
  新增全加器、四选一、移位寄存器、时钟分频器与 PWM，保留原有三个实验。
- [Tk desktop](GUI.md) with recursive discovery, English and Chinese, two themes,
  asynchronous simulation, logs, JSON and VCD export. [中文说明](GUI.zh-CN.md)。
  桌面界面为可选功能，支持从实验列表运行、导出并用外部 GTKWave 打开波形。
- [Teaching notes](TEACHING.md), issue forms and contribution guidance.
  教学与社区资料已更新，未引用用户数量或虚构评价。

## Install or upgrade · 安装或升级

Follow the [installation guide](GUIDE.md#quick-start) with Python 3.10+ and Icarus Verilog.
In an existing v0.1.0 environment, run the same wheel installation command with
`--upgrade`. Unpack the new source archive separately for all eight labs.
Run `hdl-labkit doctor` and `hdl-labkit run examples/half_adder/lab.json` from its root.
The CLI keeps JSON v1 and exit codes 0/1/2.

请按[中文快速入门](README.zh-CN.md#快速入门)准备 Python 3.10+ 和 Icarus Verilog。
从 v0.1.0 升级时，在原虚拟环境的 wheel 安装命令中加入 `--upgrade`。
将新版源码包解压到新目录，在根目录检查工具并运行半加器。命令行仍支持 JSON v1 和退出码 0/1/2。

## Release assets · 正式附件

Compare the two files with [SHA256SUMS.txt](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.2.0/SHA256SUMS.txt).
校验值来自[发行提交的 CI 构建](https://github.com/juwazaton-lgtm/hdl-labkit/actions/runs/52230181744)，适用于下列文件。

| File · 文件 | SHA-256 |
| --- | --- |
| [hdl_labkit-0.2.0-py3-none-any.whl](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.2.0/hdl_labkit-0.2.0-py3-none-any.whl) | `2df16e538d1409ae3491c933d80f2d6d8ef54b6c9cf9e3c07ffa5083cadcc965` |
| [hdl_labkit-0.2.0.tar.gz](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.2.0/hdl_labkit-0.2.0.tar.gz) | `b6172e03523a1329418dc8c069bbdac0ff75c27a47817095b433f4343ddaaa7b` |

## Verification and limits · 验证及限制

Windows and Ubuntu each passed 54 tests on Python 3.10 and 3.14.
Both [experimental macOS jobs](https://github.com/juwazaton-lgtm/hdl-labkit/actions/runs/52230181743) were cancelled.
Tk requires a graphical desktop. GTKWave is optional. Export to a new VCD filename on a filesystem with hard links.
Run only trusted HDL locally. Timeouts provide no isolation.

Windows 和 Ubuntu 在 Python 3.10、3.14 下每组均通过 54 项测试。两组 macOS 实验任务取消，尚未验证。
Tk 需要图形桌面，GTKWave 可选。VCD 导出需要全新文件名及硬链接支持。仅运行可信 HDL，超时不能隔离恶意代码。
