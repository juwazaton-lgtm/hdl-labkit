# HDL LabKit

[![CI](https://github.com/juwazaton-lgtm/hdl-labkit/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/juwazaton-lgtm/hdl-labkit/actions/workflows/ci.yml?query=branch%3Amain)
[![Latest release](https://img.shields.io/github/v/release/juwazaton-lgtm/hdl-labkit)](https://github.com/juwazaton-lgtm/hdl-labkit/releases/latest)
[![MIT](https://img.shields.io/badge/license-MIT-147d72)](../LICENSE)

[English](../README.md) · [教学指南](TEACHING.md) · [命令行参考](GUIDE.md)

**在自己的电脑上跑通第一个 Verilog 电路。** HDL LabKit 用 Icarus Verilog 仿真八个原创数字电路。
每个实验都带自检式测试平台，既能告诉你结果是否正确，也能导出波形，让你逐拍观察信号变化。

电子信息、数字电路和 FPGA 初学者可以从真值表开始，无需开发板。教师可以使用[教学指南](TEACHING.md)组织课堂练习，
也可用 JSON v1 批量检查可信实验。命令行和中英文桌面界面都在本地运行，无需云账号或 API 密钥。

**[下载 v0.2.0 正式版](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.2.0)** · [发布说明](RELEASE-0.2.0.md) · [常见问题](#常见问题)

Windows 和 Ubuntu 已通过 Python 3.10、3.14 的 CI。**v0.2.0 在 macOS 上尚未验证。**
只运行可信的 HDL。超时限制不能隔离恶意代码。

**[观看 15 秒 FSM 操作演示](TEACHING.md#demo)** · [八个图解实验](../examples/README.md)

**开发版预览 · [内置 VCD 查看器](GUI.zh-CN.md#内置查看器)**

在带 Tk 的新虚拟环境中，从本分支源码根目录运行 `python -m pip install .`，再启动
`hdl-labkit-gui`。点击 **打开 VCD…**，或成功导出后点击 **查看波形**，即可在本机测量两个边沿的时间差、比较总线及观察 X/Z。已发布的 v0.2.0 安装包不含此功能。macOS 尚未验证。

**[动手创建四位比较器](CUSTOM.md)**。开发版桌面支持组合逻辑、时序逻辑和空白模板。
编写 Verilog 和自检代码，复现失败，再用波形验证修复。用 **导入** 建立本地工程副本。

## 快速入门

### 首次准备

1. 在同一个空文件夹中保存 [wheel 安装包](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.2.0/hdl_labkit-0.2.0-py3-none-any.whl)、
   [实验源码包](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.2.0/hdl_labkit-0.2.0.tar.gz) 和
   [SHA256SUMS.txt](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.2.0/SHA256SUMS.txt)。这三个文件均在 GitHub Release 的 Assets 中。
   请选用文件名以 `hdl_labkit-` 开头的两个包，GitHub 自动生成的 Source code 压缩包不在校验清单中。
   在该目录运行 PowerShell 命令 `Get-FileHash *.whl,*.tar.gz | Format-List Hash,Path` 并逐项比对，
   macOS 使用 `shasum -a 256 -c SHA256SUMS.txt`，Linux 使用 `sha256sum -c SHA256SUMS.txt`。
   两个摘要均须与[发布说明](RELEASE-0.2.0.md)一致。若不一致，请停止安装。

2. 按 [Windows](#windows) 或 [Ubuntu](#ubuntu) 步骤准备 Python 3.10+、虚拟环境和 Icarus Verilog。
   在下载目录打开终端，完成准备后保持在同一窗口。

### 五分钟看懂第一张波形

**1. 安装并运行半加器。** wheel 包用于安装程序，源码包解压后提供八个实验。

```sh
python -m pip install --no-index --no-deps ./hdl_labkit-0.2.0-py3-none-any.whl
python -m pip show hdl-labkit
tar -xf hdl_labkit-0.2.0.tar.gz
cd hdl_labkit-0.2.0
hdl-labkit doctor
hdl-labkit run examples/half_adder/lab.json
```

确认版本为 `0.2.0`，环境检查列出了 `iverilog` 和 `vvp` 的路径。
看到单独一行 **`LABKIT_PASS`**，说明半加器的四组输入都通过了自检。

**2. 导出并查看结果。** 留在解压后的目录，在支持硬链接的本地磁盘使用新文件名。

```sh
hdl-labkit run examples/half_adder/lab.json --json --vcd half-adder.vcd
```

检查 JSON 中的 `"status": "pass"`、`"exit_code": 0` 和 `vcd` 路径。
若已安装 GTKWave，运行 `gtkwave half-adder.vcd`，展开 `tb`，添加 `a`、`b`、`sum`、`carry`。
在 3 ns 时，两个输入都为 1，和变为 0，进位变为 1。可对照[半加器真值表](TEACHING.md)。

**3. 打开桌面界面。** 有图形桌面和 Tk 时运行

```sh
python -m hdl_labkit.gui
```

[图形界面](GUI.zh-CN.md)自动扫描 `examples/`。切换到中文，选中 `half_adder`，检查文件后勾选信任，
点击 **运行仿真**，应显示 **PASS**。没有 Tk 也能用命令行完成前两步。

![桌面界面列出八个实验并显示移位寄存器的 JSON 报告](gui/dark.png)

## 八个原创实验

| 实验 | `examples/` 下的目录 | 运行前先想一想 |
| --- | --- | --- |
| [半加器](../examples/half_adder/README.md) | `half_adder` | 为什么 1 + 1 会产生进位？ |
| [全加器](../examples/full_adder/README.md) | `full_adder` | 输入进位如何影响结果？ |
| [四选一多路选择器](../examples/mux4/README.md) | `mux4` | 选择信号让哪一路通过？ |
| [二位计数器](../examples/counter/README.md) | `counter` | 二进制 11 之后是什么？ |
| [移位寄存器](../examples/shift_register/README.md) | `shift_register` | 使能为低时数据如何变化？ |
| [时钟分频器](../examples/clock_divider/README.md) | `clock_divider` | 奇数分频如何影响占空比？ |
| [PWM 发生器](../examples/pwm/README.md) | `pwm` | 新占空比何时生效？ |
| [101 序列检测器](../examples/fsm/README.md) | `fsm` | 两次匹配能共用一位吗？ |

按[实验目录](../examples/README.md)依次练习。想挑战时序问题，可以试试
`hdl-labkit run examples/fsm/lab.json --json --vcd detector.vcd`。
在 `10101` 中，前后两个 `101` 共用中间的一位。

![序列检测器在 35、55 和 165 ns 开始输出三个脉冲](media/fsm.svg)

![半加器、计数器和序列检测器的实际终端结果](media/terminal.svg)

[复现图示](TEACHING.md#reproduce) · [参与贡献](../CONTRIBUTING.md) · [更新日志](../CHANGELOG.md)

[缺陷报告](https://github.com/juwazaton-lgtm/hdl-labkit/issues/new?template=bug.yml) · [功能建议](https://github.com/juwazaton-lgtm/hdl-labkit/issues/new?template=feature.yml) · [使用反馈](https://github.com/juwazaton-lgtm/hdl-labkit/issues/new?template=first-run.yml)

## 准备环境

在下载文件所在目录按系统选择以下一组命令，完成后用 `python --version` 确认版本至少为 3.10，再返回上方快速入门。新环境推荐 Python 3.14。

### Windows

安装 64 位 Python 和 [MSYS2](https://www.msys2.org/)。在 MSYS2 UCRT64 终端安装
[Icarus](https://packages.msys2.org/packages/mingw-w64-ucrt-x86_64-iverilog)。

```sh
pacman -S --needed mingw-w64-ucrt-x86_64-iverilog
```

回到下载文件所在目录，在 PowerShell 执行以下命令。按实际位置调整 MSYS2 路径，修改仅对当前会话生效。可用 `py --list` 检查已安装版本，将 `-3.14` 换成对应版本（至少 3.10）。

```powershell
py -3.14 -m venv .venv
$env:Path = "$PWD\.venv\Scripts;C:\msys64\ucrt64\bin;$env:Path"
```

### Ubuntu

需要图形界面时，在下方安装命令中加上 `python3-tk`。只用命令行可跳过该组件。

```sh
sudo apt-get update
sudo apt-get install -y python3 python3-venv iverilog
python3 --version
python3 -m venv .venv
. .venv/bin/activate
```

### macOS（Apple 芯片）

**v0.2.0 尚未验证此平台。** 以下命令仅供试用。在原生终端中使用 [Homebrew](https://formulae.brew.sh/formula/icarus-verilog)。

```sh
brew install python@3.14 icarus-verilog
python3.14 -m venv .venv
. .venv/bin/activate
```

### 验证范围

| 环境 | Python | Icarus Verilog |
| --- | --- | --- |
| Ubuntu 26.04 x86-64 | 3.10、3.14 | 12.0 |
| macOS arm64（实验性） | 3.10、3.14 | v0.2.0 未验证 |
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
请在 v0.2.0 源码包根目录运行。历史版本 v0.1.0 只包含三个实验。
八个实验均支持 `--vcd 文件名`。默认不生成波形。可以将仿真结果导出到新文件，再用单独安装的 GTKWave 打开。本分支也可直接用内置查看器。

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

完成快速入门后，在源码包根目录运行 `python -m hdl_labkit.gui`。环境设置见 [GUI 使用指南](GUI.zh-CN.md)。
需要 Tkinter 和图形桌面。原版 v0.1.0 发行包不包含此功能。

## 常见问题

| 现象 | 处理方法 |
| --- | --- |
| 找不到 Python 或版本过低 | Windows 用 `py --list`，Ubuntu 用 `python3 --version`。选择 3.10 以上版本（含 3.10），在新目录创建虚拟环境。如果 Ubuntu 缺少 venv，安装 `python3-venv`。 |
| 安装后命令仍不可用 | 在已启用的环境运行 `python -m pip show hdl-labkit` 和 `python -m hdl_labkit doctor`。Ubuntu 用 `command -v iverilog vvp` 检查 PATH。 |
| 界面没有实验 | 确认已解压源码包，从 `hdl_labkit-0.2.0` 启动，或点击 **选择目录** 并选中 `examples`。 |
| Tkinter 窗口打不开 | 在图形桌面执行 `python -m tkinter`。Windows 在 Python 安装器中启用 Tcl/Tk，Ubuntu 系统 Python 安装 `python3-tk`。无图形桌面可用命令行。 |
| GTKWave 找不到或没有曲线 | 导出 VCD 不需要查看器。另装 GTKWave，把 `gtkwave` 加入 PATH 后重启 GUI。打开文件，展开 `tb`，添加信号并缩放至全程。 |
| 实验失败 | 先读第一条编译或自检错误。用 `--json` 区分编译或仿真失败（1）与环境或导出错误（2）。 |


- `doctor` 应列出两个工具的路径。返回 2 时，在同一终端运行 `iverilog -V` 和 `vvp -V`。
  Windows 可运行 `Get-Command python, hdl-labkit, iverilog, vvp` 确认没有混用多个安装目录。
  保留模拟器同目录中的 DLL。
- Windows 添加 GTKWave 后若突然编译失败，即使 `doctor` 能找到工具，也请尝试把当前终端 PATH 中的
  Icarus 工具目录放在 GTKWave 目录之前，再从该终端重新启动 GUI。部分 Windows 工具包可能相互影响。
- 找不到 `hdl-labkit` 时，重新进入虚拟环境。找不到清单时，在源码根目录运行或提供清单的绝对路径。
- 导出失败时，检查文件是否已存在以及本地文件系统是否支持硬链接。避开目录联接和其他 Windows 重解析点。
  支持 macOS 标准的 `/tmp`、`/var` 系统别名。
- 开发者可按[发布清单](RELEASE.md)构建后运行 `python scripts/check_wheel.py` 复现 CI 检查。脚本在源码目录之外新建环境并离线安装 wheel，
  检查元数据、许可证、当前源码中的全部实验和完整测试套件。缺少 Icarus 会导致验证失败。
  Windows 账户权限不足时允许跳过符号链接创建测试，目录联接测试仍须通过。

遇到可复现的问题，请[提交已脱敏的缺陷报告](https://github.com/juwazaton-lgtm/hdl-labkit/issues/new?template=bug.yml)。参见 [v0.2.0 发布检查清单](RELEASE.md)和[更新日志](../CHANGELOG.md)。

只运行可信的本地代码；超时和临时目录不等于安全沙箱。禁止将原型直接部署成陌生人代码提交服务。
