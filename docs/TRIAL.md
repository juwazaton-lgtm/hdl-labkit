# v0.3.0 · Install, upgrade and try / 正式版安装、升级与试用

[Release notes / 发布说明](RELEASE-0.3.0.md) · [English setup](GUIDE.md#platform-setup) · [中文环境准备](README.zh-CN.md#准备环境)

## Download · 下载

Save the following three files from [GitHub Releases v0.3.0](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.3.0) in a new folder.
Skip GitHub's automatic source snapshots. No CI download is needed.

从正式发布页下载以下三个附件，保存在同一空目录。请勿使用 GitHub 自动生成的 Source code 压缩包。

- [hdl_labkit-0.3.0-py3-none-any.whl](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.3.0/hdl_labkit-0.3.0-py3-none-any.whl) — CLI and desktop / 程序
- [hdl_labkit-0.3.0.tar.gz](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.3.0/hdl_labkit-0.3.0.tar.gz) — eight labs and teaching materials / 八个实验及教材
- [SHA256SUMS.txt](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.3.0/SHA256SUMS.txt) — checksums / 校验清单

In PowerShell run `Get-FileHash *.whl,*.tar.gz | Format-List Hash,Path`.
On Ubuntu run `sha256sum -c SHA256SUMS.txt`. Compare both hashes with the
[release table](RELEASE-0.3.0.md). Stop if either differs.
核对两个摘要与正式版校验清单及发布说明是否一致。任一不符请停止安装。

## Offline installation · 离线安装

Prepare Python 3.10+, Icarus and optionally Tk first. From the download
directory create a disposable environment with `python -m venv trial-env`.
Activate it with `.\trial-env\Scripts\Activate.ps1` in PowerShell or
`source trial-env/bin/activate` in Bash. Keep the same terminal open.

请先准备 Python、Icarus 和可选的 Tk。在下载目录新建并激活独立虚拟环境。
以下安装命令无需访问软件包索引。请先确认解压目标目录不存在。

```sh
python -m pip install --no-index --no-deps ./hdl_labkit-0.3.0-py3-none-any.whl
python -m pip check
python -m pip show hdl-labkit
hdl-labkit doctor
tar -xf hdl_labkit-0.3.0.tar.gz
cd hdl_labkit-0.3.0
hdl-labkit run examples/half_adder/lab.json
hdl-labkit run examples/pwm/lab.json --json --vcd trial.vcd
hdl-labkit-gui
```

## Upgrade · 从 v0.2.0 升级

For a separate test, install the [verified v0.2.0 wheel](RELEASE-0.2.0.md)
in another disposable environment. Close the GUI and back up personal projects.
From the v0.3.0 download folder run the commands below. Extract the matching
0.3.0 examples separately. Avoid reusing an older examples folder.

在另一独立环境中先安装已校验的 v0.2.0 wheel，关闭 GUI，备份个人工程。
从 v0.3.0 下载目录运行下列命令。请单独解压配套实验目录，不要覆盖旧实验。

```sh
python -m pip install --no-index --no-deps --upgrade ./hdl_labkit-0.3.0-py3-none-any.whl
python -m pip check
python -m pip show hdl-labkit
hdl-labkit doctor
```

## Try both environments · 两种安装方式均请核对

- [ ] Version 0.3.0, both simulators visible, half-adder LABKIT_PASS and PWM JSON
      v1 pass with a nonempty VCD. Use a fresh filename on each run.
      确认版本、工具、半加器自检、PWM 报告和非空波形，每次导出换新文件名。
- [ ] Start the GUI in the extracted folder. Confirm eight labs, both languages
      and both themes. Review trusted HDL before running. Compare log and JSON.
      从解压目录启动，确认八个实验、中英文及深浅主题。审阅代码再确认信任，核对日志与 JSON。
- [ ] Export the FSM trace, open the viewer and measure 35 to 55 ns on
      `tb.detected`. Expect Δt = 20 ns. 导出 FSM 波形，用双游标核对前两个上升沿。
- [ ] Follow the [comparator exercise](CUSTOM.md). Create, save, break, locate,
      repair, re-run and view the export. Import a copy and check trust is cleared.
      按教程复现通过、失败、定位、修复和查看波形。导入副本后确认未自动勾选信任。
- [ ] Close the app. Outside the extracted folder run `python -m pip uninstall hdl-labkit`
      in the disposable environment. Confirm `python -m pip show hdl-labkit`
      no longer finds the package. 卸载应保留个人工程、解压文件和导出波形。
- [ ] Share optional [first-hand feedback](FEEDBACK.md). Redact personal details
      and paths. 自愿反馈，勿上传私人代码、原始日志或凭据。
