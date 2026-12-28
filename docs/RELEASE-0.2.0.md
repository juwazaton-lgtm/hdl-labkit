# HDL LabKit v0.2.0 · Release candidate / 发布说明草案

Unpublished. The candidate uses version 0.2.0. It does not change the v0.1.0 tag or assets.
本候选版尚未发布。历史 v0.1.0 标签和附件保持原样。

## What changed · 主要变化

- [Eight labs](../examples/README.md) include five new designs, self-checking testbenches,
  bilingual lessons, exercises and diagrams reproduced from real Icarus traces.
  新增全加器、四选一、移位寄存器、时钟分频器与 PWM，保留原有三个实验。
- [Tk desktop](GUI.md) with recursive discovery, English and Chinese, two themes,
  asynchronous simulation, logs, JSON and VCD export. [中文说明](GUI.zh-CN.md)。
  桌面界面为可选功能，支持从实验列表运行、导出并用外部 GTKWave 打开波形。
- [Teaching notes](TEACHING.md), issue forms and contribution guidance.
  教学与社区资料已更新，未引用用户数量或虚构评价。

## Upgrade and limits · 升级和限制

Follow the [trial guide](TRIAL.md). The wheel installs the CLI and desktop.
Unpack the matching source distribution to get the examples. Python 3.10+
and Icarus Verilog are required. The CLI retains JSON v1 and exit codes 0/1/2.
Keep a separate environment for v0.1.0 if needed. MIT licensed.

请按[试用指南](TRIAL.md)安装。Tk 需要图形桌面，GTKWave 另装，导出 VCD 需要
支持硬链接的目录和全新文件名。仅运行可信的本地 HDL，超时不能隔离恶意代码。
Windows 和 Ubuntu 各有 Python 3.10、3.14 两项必过检查。
macOS 同版本组合单独实验验证，未获得运行器时不能视为通过。

Before publication, record final main CI links and package digests in the release.
Obtain separate owner approval. Follow the [checklist](RELEASE.md).
