# HDL LabKit v0.3.0 · Draft release notes / 发布说明草案

**Unpublished trial candidate.** Package metadata reads 0.3.0 for acceptance
testing. No v0.3.0 tag, GitHub Release or PyPI upload is implied. The latest
official release is [v0.2.0](RELEASE-0.2.0.md).

**尚未正式发布。** 试用包元数据为 0.3.0，供验收。没有创建 v0.3.0 标签、GitHub Release
或 PyPI 发布。当前正式版仍为 [v0.2.0](RELEASE-0.2.0.md)。

[Install, upgrade and try / 安装、升级与试用](TRIAL.md) · [Feedback / 反馈](FEEDBACK.md)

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
Required checks cover Windows and Ubuntu with Python 3.10 and 3.14. Check the
exact PR run for outcomes. **macOS is experimental and unverified.**

需要 Python 3.10+ 和 Icarus，桌面需 Tk 及图形环境。MIT 许可证，无新增 Python 运行时依赖。
CLI、JSON v1 和退出码 0/1/2 不变。实验与教材在配套源码包中。必需 CI 覆盖 Windows、
Ubuntu 的 Python 3.10 和 3.14，结果见对应 PR。**macOS 独立实验性验证，尚未确认兼容。**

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
