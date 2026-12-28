# HDL LabKit

[![CI](https://github.com/juwazaton-lgtm/hdl-labkit/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/juwazaton-lgtm/hdl-labkit/actions/workflows/ci.yml?query=branch%3Amain)
[![Latest release](https://img.shields.io/github/v/release/juwazaton-lgtm/hdl-labkit)](https://github.com/juwazaton-lgtm/hdl-labkit/releases/latest)
[![MIT](https://img.shields.io/badge/license-MIT-147d72)](../LICENSE)

[English](../README.md) · [教学指南](TEACHING.md) · [命令行参考](GUIDE.md)

二位计数器加到 3 后会怎样？输入 10101，电路能识别几次 101？
用 Icarus Verilog 在本机运行八个自检实验，先看终端结论，再逐拍核对波形。
也可用 JSON v1 读取结果，批量检查可信的本地实验。

![三个真实实验的通过标记与 JSON 摘要](media/terminal.svg)

**[下载 v0.2.0 正式版](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.2.0)** · 2026-12-28

[八个实验](../examples/README.md) · [试用指南](TRIAL.md) · [发布说明](RELEASE-0.2.0.md)

在解压后的源码根目录执行 `python -m hdl_labkit.gui`，可用[桌面界面](GUI.zh-CN.md)运行全部实验。
不安装 Tk 也可以使用 CLI。

![八个实验和移位寄存器的真实 JSON 报告](gui/dark.png)

## 快速入门

需要 Python 3.10 及以上版本，并确保能从 PATH 找到 `iverilog` 和 `vvp`。
首次安装请先按下方对应系统的步骤准备环境。试用无需 Git、编译 Python 包或注册账号。

1. 在同一个空文件夹中保存 [wheel 安装包](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.2.0/hdl_labkit-0.2.0-py3-none-any.whl)、
   [实验源码包](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.2.0/hdl_labkit-0.2.0.tar.gz) 和
   [SHA256SUMS.txt](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.2.0/SHA256SUMS.txt)。这三个文件均在 GitHub Release 的 Assets 中。
   请选用文件名以 `hdl_labkit-` 开头的两个包，GitHub 自动生成的 Source code 压缩包不在校验清单中。
   在该目录运行 PowerShell 命令 `Get-FileHash *.whl,*.tar.gz | Format-List Hash,Path` 并逐项比对，
   macOS 使用 `shasum -a 256 -c SHA256SUMS.txt`，Linux 使用 `sha256sum -c SHA256SUMS.txt`。
   两个摘要均须与[发布说明](RELEASE-0.2.0.md)一致。若不一致，请停止安装。
2. 在该文件夹打开已启用虚拟环境的终端。wheel 用于安装命令行工具。
   八个实验位于源码包解压后的 `hdl_labkit-0.2.0/examples/`，需要另外解压。

```sh
python -m pip install --no-index --no-deps ./hdl_labkit-0.2.0-py3-none-any.whl
python -m pip show hdl-labkit
hdl-labkit doctor
tar -xf hdl_labkit-0.2.0.tar.gz
cd hdl_labkit-0.2.0
hdl-labkit run examples/half_adder/lab.json
```

如果已取得可信仓库源码，可直接在根目录运行 `python -m pip install .`，再在同一目录执行 `hdl-labkit doctor` 和 `hdl-labkit run examples/half_adder/lab.json`。

先确认版本为 `0.2.0`，再检查两个仿真工具的路径。半加器通过时会单独输出一行
`LABKIT_PASS`。保持在当前目录，继续运行计数器和序列检测器。

```sh
hdl-labkit run examples/counter/lab.json --json
hdl-labkit run examples/fsm/lab.json --json --vcd first-run.vcd
```

两份报告都应包含 `"status": "pass"` 和 `"exit_code": 0`。
最后一条还应在当前目录生成 `first-run.vcd`。已安装 GTKWave 时可运行
`gtkwave first-run.vcd`。
![序列检测器在 35、55 和 165 ns 开始输出三个脉冲](media/fsm.svg)

前两个脉冲对应 10101 中共享中间那一位的两次匹配。上方终端图只列出通过标记和部分 JSON 字段，
波形图由实际 VCD 绘制。[复现实验](TEACHING.md#reproduce) · [反馈使用体验](FEEDBACK.md) · [参与贡献](../CONTRIBUTING.md)

## 准备环境

在下载文件所在目录按系统选择以下一组命令，完成后返回上方快速入门。新环境推荐 Python 3.14。

### Windows

安装 64 位 Python 和 [MSYS2](https://www.msys2.org/)。在 MSYS2 UCRT64 终端安装
[Icarus](https://packages.msys2.org/packages/mingw-w64-ucrt-x86_64-iverilog)。

```sh
pacman -S --needed mingw-w64-ucrt-x86_64-iverilog
```

回到下载文件所在目录，在 PowerShell 执行以下命令。按实际位置调整 MSYS2 路径，修改仅对当前会话生效。

```powershell
py -3.14 -m venv .venv
$env:Path = "$PWD\.venv\Scripts;C:\msys64\ucrt64\bin;$env:Path"
```

### Linux（Ubuntu）

```sh
sudo apt-get update
sudo apt-get install -y python3 python3-venv iverilog
python3 -m venv .venv
. .venv/bin/activate
```

### macOS（Apple 芯片）

在原生终端中使用 [Homebrew](https://formulae.brew.sh/formula/icarus-verilog)。

```sh
brew install python@3.14 icarus-verilog
python3.14 -m venv .venv
. .venv/bin/activate
```

### 验证范围

| 环境 | Python | Icarus Verilog |
| --- | --- | --- |
| Ubuntu 26.04 x86-64 | 3.10、3.14 | 12.0 |
| macOS arm64（实验性） | 3.10、3.14 | 以实际运行结果为准 |
| Windows Server 2025 x64 | 3.10、3.14 | 13.0 UCRT64 |
| Windows 11 x64 | 3.13 | 13.0 MINGW64 |

具体结果和跳过原因见对应提交的 CI 记录。其他系统版本和架构尚未验证。

[两位同步计数器实验](../examples/counter/README.md)检查同步复位、逐拍加 1 和从 3 回到 0。
[101 序列检测器](../examples/fsm/README.md)检查同步复位、重叠匹配、失配和输出脉冲。
默认文本模式成功时输出 `LABKIT_PASS`。加上 `--json` 后，标准输出只包含一行 JSON。
[版本 1 的字段说明](GUIDE.md#json-results-schema-version-1)列出了每个字段的含义。

自动化程序应读取 `status` 和 `exit_code`。通过为 `pass`（0），编译或仿真失败为 `fail`（1），
清单、环境、执行、导出错误或超时为 `error`（2）。`phase` 表示最后执行的阶段，
`message` 是运行器的诊断信息，`stdout` 和 `stderr` 保存已完成阶段的工具输出。

## 导出和查看 VCD 波形

[八个实验的教学目录](../examples/README.md)包含五个在 v0.1.0 发布后新增的实验。
请在当前仓库源码根目录运行，历史发行包仍含三个实验。
八个实验均支持 `--vcd 文件名`。默认不生成波形。可以将仿真结果导出到新文件，再用单独安装的 GTKWave 打开。工具不含内置波形查看器。

```sh
hdl-labkit run examples/fsm/lab.json --vcd detector.vcd --json
gtkwave detector.vcd
```

自建实验时，在 `lab.json` 中声明 `"vcd": "traces/signals.vcd"`。
这个相对路径从仿真临时目录起算。使用正斜杠分隔子目录，不允许绝对路径、空路径段、
`.`、`..` 或保留名称。运行器会建立所需子目录，向 vvp 传入 `+labkit_vcd`，只读取指定文件。
在测试平台中用 `$test$plusargs("labkit_vcd")` 控制 `$dumpfile` 和 `$dumpvars`，
并让 `$dumpfile` 与清单路径一致。参见[示例代码](GUIDE.md#export-a-vcd-waveform)。

`--vcd` 指定的目标相对路径从当前工作目录起算，也可用本机绝对路径。
请选择已存在的可信目录，路径中不要使用 `..` 或符号链接。
只有仿真通过后才会检查波形文件及其头部。运行器先在目标目录暂存副本，再通过硬链接创建目标文件，
不会覆盖已有文件。目标文件系统必须支持硬链接。仿真失败或超时会清理临时文件。

JSON v1 仅在导出成功时增加字符串字段 `vcd`，值为目标路径，`phase` 仍为 `simulate`。
请求导出时，清单缺少声明或声明无效返回 `manifest` 阶段错误。
波形缺失、目标已存在或写入失败返回 `export` 阶段错误。两类错误退出码均为 2。

## 可选桌面界面

使用包含 [GUI 使用指南](GUI.zh-CN.md) 的源码，在根目录执行
`python -m pip install .`，然后运行 `python -m hdl_labkit.gui`。
需要 Tkinter 和图形桌面。原版 v0.1.0 发行包不包含此功能。

## 常见问题

- `doctor` 应列出两个工具的路径。返回 2 时，在同一终端运行 `iverilog -V` 和 `vvp -V`。
  Windows 可运行 `Get-Command python, hdl-labkit, iverilog, vvp` 确认没有混用多个安装目录。
  保留模拟器同目录中的 DLL。
- 找不到 `hdl-labkit` 时，重新进入虚拟环境。找不到清单时，在源码根目录运行或提供清单的绝对路径。
- 导出失败时，检查文件是否已存在以及本地文件系统是否支持硬链接。避开目录联接和其他 Windows 重解析点。
  支持 macOS 标准的 `/tmp`、`/var` 系统别名。
- 开发者可按[发布清单](RELEASE.md)构建后运行 `python scripts/check_wheel.py` 复现 CI 检查。脚本在源码目录之外新建环境并离线安装 wheel，
  检查元数据、许可证、当前源码中的全部实验和完整测试套件。缺少 Icarus 会导致验证失败。
  Windows 账户权限不足时允许跳过符号链接创建测试，目录联接测试仍须通过。

遇到可复现的问题，可按[缺陷报告指南](../CONTRIBUTING.md)提供已脱敏的信息。参见 [v0.2.0 发布检查清单](RELEASE.md)和[更新日志](../CHANGELOG.md)。

只运行可信的本地代码；超时和临时目录不等于安全沙箱。禁止将原型直接部署成陌生人代码提交服务。
