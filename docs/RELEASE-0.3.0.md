# HDL LabKit v0.3.0 · Release notes / 正式版发布说明

**[Released on GitHub / 正式发布](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.3.0) · 2026-12-29** · [Commit / 发布提交](https://github.com/juwazaton-lgtm/hdl-labkit/commit/339034cb701f55d922ca2286a1ba90e2cb1751a9)

[Install or upgrade / 安装与升级](TRIAL.md) · [Feedback / 使用反馈](FEEDBACK.md) · [Previous release / 上一版](RELEASE-0.2.0.md)

## Downloads and verification · 下载与校验

| Release file · 正式附件 | SHA256 |
| --- | --- |
| [hdl_labkit-0.3.0-py3-none-any.whl](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.3.0/hdl_labkit-0.3.0-py3-none-any.whl) | `6ab76e9ed3ec3d182b6033a9eb2d753ea3c26e87b67d84bba00c59095d4a7c83` |
| [hdl_labkit-0.3.0.tar.gz](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.3.0/hdl_labkit-0.3.0.tar.gz) | `288de230477b2ac4da8b7a3da012e39deff2cde3179a9b48ad7572faf05b8c66` |

Compare both files with [SHA256SUMS.txt](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.3.0/SHA256SUMS.txt). The wheel installs the CLI and desktop.
The source distribution includes the eight labs, exercises and teaching materials.
The archive contains the documentation snapshot from before publication. Use the
[current installation guide](https://github.com/juwazaton-lgtm/hdl-labkit/blob/main/docs/TRIAL.md) for download instructions.

请核对两个文件与校验清单的摘要。wheel 安装命令行和桌面程序，源码包提供八个实验与教学资料。
正式附件内的说明保留了发布前的文字，下载和安装请以[在线中文指南](https://github.com/juwazaton-lgtm/hdl-labkit/blob/main/docs/README.zh-CN.md)为准。

## Release verification · 发布验证

[Windows and Ubuntu CI](https://github.com/juwazaton-lgtm/hdl-labkit/actions/runs/52461401194) passed all 77 tests on each OS with Python 3.10 and 3.14.
That is **308 test executions, zero skips** across four environments. Installed Tk checks also passed.
Both [experimental macOS jobs](https://github.com/juwazaton-lgtm/hdl-labkit/actions/runs/52461401266) were cancelled before any test steps ran.
**macOS is unverified.**

Windows 和 Ubuntu 分别搭配 Python 3.10、3.14，共四组，每组 77 项全部通过，
累计执行 308 次，零跳过。安装后的 Tk 交互检查也通过。两组 macOS 任务均在测试开始前取消，**macOS 尚未验证**。

## Since v0.2.0 · 本次变化

- Open an existing local VCD or a successful export in the Tk [waveform viewer](GUI.md#built-in-viewer).
  Filter hierarchical signals, compare BIN/DEC/HEX values and measure time with
  two cursors. GTKWave remains optional.
  [内置查看器](GUI.zh-CN.md#内置查看器)支持四态数字信号、总线进制切换、缩放平移及双游标测量。
- Create combinational, synchronous or blank projects. Import copies, edit
  Verilog and testbenches, save with conflict checks and follow recognized
  Icarus diagnostics. Try the [four-bit comparator](CUSTOM.md).
  自定义工程支持三类模板、导入副本、代码高亮、未保存提醒及错误行定位。
- Expanded [teaching materials](TEACHING.md) for all eight original labs,
  including measured traces, diagrams, a recorded demo and classroom exercises.
  Added repository Skills and installed Tk verification on Windows alongside Ubuntu.
  八个原有实验补充双语教学资料、实测波形和课堂练习。新增仓库 Skills 和 Windows 安装后窗口验收。

## Compatibility and limits · 兼容性与限制

Python 3.10+, Icarus Verilog on PATH and a graphical Tk installation for the
desktop. No required third-party Python runtime packages. MIT license. CLI
arguments, JSON v1 and exit codes 0/1/2 are unchanged. The wheel installs
the program. Extract the matching source archive for examples and lessons.

需要 Python 3.10+ 和 Icarus，桌面需 Tk 及图形环境。MIT 许可证，无新增 Python 运行时依赖。
CLI、JSON v1 和退出码 0/1/2 不变。实验与教材在配套源码包中。

- Digital ASCII VCD subset. At most 8 MiB, 1,024 declarations, 256 bits per
  signal, 200,000 changes and eight displayed rows. Dense views summarize activity.
  仅支持数字 ASCII VCD 子集，最多 8 MiB、1024 个声明、每路 256 位、20 万次变化，
  同时显示八路。密集区域需放大。
- The editor handles 1–32 UTF-8 .v/.sv sources up to 256 KiB each. Add new
  files to the manifest. Check dependencies separately after import.
  编辑器每工程支持 1–32 个 UTF-8 源文件，每个最多 256 KiB。新文件需加入清单，
  导入后请另查依赖。
- Only run trusted local HDL. Timeouts and temporary folders provide no
  security isolation. Review sources and includes before confirming trust.
  仅运行可信本地 HDL。请先审阅源码和包含文件。超时和临时目录不是安全沙箱。
