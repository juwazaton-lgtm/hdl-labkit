# v0.3.0 · 分平台文案 / Community drafts

仅供维护者审阅。每个平台选用一种语言，按实际身份署名。发布前核对版规、群规和推广许可，禁止批量转发、冒充用户或以 Star 换帮助。下列第一人称仅供项目维护者使用。

For review only. Choose one language per audience. The speaker is the maintainer. Ask permission where needed, disclose affiliation and respect local posting rules. No scheduled posts or unsolicited direct messages.

[图片与替代文字 / Media](README.md) · [招募与分流 / Trial plan](trial-plan.md) · [视频 / Video](video.md)

## CSDN · 跟着命令做 / Hands-on tutorial

### 第一次跑 Verilog 仿真，怎样知道半加器真的算对了？

我是 HDL LabKit 的维护者。先猜一道题，两个输入都是 1 时，为什么和位反而是 0？

从 [v0.3.0 正式版](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.3.0) 下载 wheel、tar.gz 和校验清单。按[中文入门](https://juwazaton-lgtm.github.io/hdl-labkit/zh/#start)准备 Python 3.10+ 和 Icarus Verilog。安装 wheel，解压配套源码，在包含 examples 的目录运行：

```sh
hdl-labkit doctor
hdl-labkit run examples/half_adder/lab.json
hdl-labkit run examples/half_adder/lab.json --json --vcd first.vcd
hdl-labkit-gui
```

检查 `LABKIT_PASS`。在带 Tk 的桌面选择“打开 VCD…”，载入 first.vcd，找到 3 ns。此时 a、b 都是 1，sum 为 0，carry 为 1。把进位放在高位，得到二进制 10。再次导出请换新文件名。

如果第一次运行停在环境检测，欢迎只写下找不到哪个工具，不必贴本机完整路径。Windows 和 Ubuntu 已验证，macOS 尚未验证。

### What does a passing half-adder test actually prove?

I maintain HDL LabKit. Try predicting the two output bits when both inputs are high. Follow the [setup guide](https://juwazaton-lgtm.github.io/hdl-labkit/#start) and run the following in the extracted lab folder.

```sh
hdl-labkit doctor
hdl-labkit run examples/half_adder/lab.json
hdl-labkit run examples/half_adder/lab.json --json --vcd first.vcd
hdl-labkit-gui
```

Check for `LABKIT_PASS`, then open the new VCD in the Tk desktop. At 3 ns, sum is 0 and carry is 1. Read carry first and you get binary 10. Use a fresh filename on the next run. If setup stopped, which tool was missing? Omit private paths. Tested on Windows and Ubuntu. macOS remains unverified.

## 知乎 · 从概念误区切入 / Conceptual explanation

### 为什么输入 10101 可以连续检测到两次 101？

把序列从左到右编号。第一段占第 1–3 位，第二段占第 3–5 位。关键在第 3 位，既结束第一次匹配，又能启动下一次匹配。如果每次命中后都无条件回到“什么也没收到”的状态，第二次就可能被漏掉。

我维护的 HDL LabKit 有一个可以复现实验的 101 检测器。运行 fsm，导出 VCD，在 `tb.detected` 的前两个上升沿放置游标。读数是 35 ns 和 55 ns，间隔 20 ns，正好两个时钟周期。再把第二个游标移到 45 ns，就能看出第一个脉冲本身只有 10 ns 宽。两个量测的是不同问题。

[查看原始实验和自检代码](https://github.com/juwazaton-lgtm/hdl-labkit/tree/main/examples/fsm) · [中文官网](https://juwazaton-lgtm.github.io/hdl-labkit/zh/)。如果让你改成不允许重叠的检测器，命中后会保留什么状态？

### How can five bits contain two matches for a three-bit pattern?

Number the bits of 10101. The first match occupies positions 1–3, the second 3–5. Bit 3 completes one match and starts the next. A detector that forgets every bit after a hit can miss the second match.

I maintain HDL LabKit. In the [101 detector lab](https://github.com/juwazaton-lgtm/hdl-labkit/tree/main/examples/fsm), place cursors on the first two rising edges of `tb.detected`. They occur at 35 and 55 ns, two clock cycles apart. Move the second cursor to the falling edge at 45 ns. Now you are measuring a 10 ns pulse width. What state would you keep after a hit if overlap were forbidden?

## Reddit · 技术讨论与可用性 / Peer review

### I maintain an open-source Verilog lab kit. Would you start with a failing test or a waveform?

I'm looking for first-time Verilog learners to try one small exercise in HDL LabKit v0.3.0. It runs Icarus locally and includes eight self-checking labs, a Tk editor and a digital VCD viewer. No FPGA board required.

Try changing `a > b` to `a >= b` in the four-bit comparator template. The first failure points to the assertion in the testbench. Was it clear where to look next? If installation stopped you, that is useful too. Please omit private HDL, paths and full logs.

[Project and setup](https://juwazaton-lgtm.github.io/hdl-labkit/) · [Comparator walkthrough](https://github.com/juwazaton-lgtm/hdl-labkit/blob/main/docs/CUSTOM.md). MIT, Windows and Ubuntu tested. macOS unverified.

### 初学 Verilog 时，你会先看失败的断言还是波形？

我是开源项目 HDL LabKit 的维护者，想邀请刚接触 Verilog 的同学试一个小练习。项目用 Icarus 在本机仿真，有八个自检实验、Tk 编辑器和数字波形查看器，不需要开发板。

在[四位比较器模板](https://github.com/juwazaton-lgtm/hdl-labkit/blob/main/docs/CUSTOM.md)中把 `a > b` 改成 `a >= b`。报错指向测试平台的断言。看到这一行后，你知道下一步该查哪里吗？安装没成功也欢迎反馈。请勿贴私人代码、路径或原始日志。[官网](https://juwazaton-lgtm.github.io/hdl-labkit/zh/)。Windows、Ubuntu 已验证，macOS 尚未验证。

## V2EX · 工具链与工程体验 / Tooling and workflow

### [分享创造] 用 Python 和 Icarus 把 Verilog 自检、JSON 报告和看波形串起来

我维护的 HDL LabKit v0.3.0 用一份 lab.json 描述仿真顶层和源码顺序。CLI 与 Tk 工作台共用执行流程。想脚本化时可运行 `hdl-labkit run examples/counter/lab.json --json --vcd counter.vcd`，退出码 0、1、2 分别表示通过、失败、执行错误。

桌面可导入本地工程副本。内置查看器支持双游标和四态数字波形，文件上限 8 MiB，也可用 GTKWave。只运行审阅过的可信 HDL，超时不是沙箱。

想请大家试试从命令行切换到桌面的过程。哪一步需要重复配置？[源码与 MIT 许可证](https://github.com/juwazaton-lgtm/hdl-labkit) · [安装](https://juwazaton-lgtm.github.io/hdl-labkit/zh/#start)。Windows、Ubuntu 已验证，macOS 尚未验证。

### A local Python and Icarus workflow for Verilog checks, JSON and waveforms

I maintain HDL LabKit. A lab.json defines the simulation top and source order. The Tk workbench calls the same runner as the CLI. Try `hdl-labkit run examples/counter/lab.json --json --vcd counter.vcd` with a fresh output path. Exit codes 0, 1 and 2 mean pass, failure and execution error.

The desktop imports project copies and includes a four-state digital viewer with dual cursors and an 8 MiB limit. GTKWave is optional. Only run trusted HDL. Timeouts provide no isolation.

Where did switching from CLI to desktop make you repeat a step? [MIT source](https://github.com/juwazaton-lgtm/hdl-labkit) · [Setup](https://juwazaton-lgtm.github.io/hdl-labkit/#start). Windows and Ubuntu tested. macOS unverified.

## 高校电子工程学习群 · 低门槛邀请 / Campus invitation

### 有同学愿意试一个半加器小实验吗？

我是 HDL LabKit 的维护者，想邀请正在学数字电路、EDA、Verilog 或 FPGA 的同学自愿试用。用 Windows 或 Ubuntu 电脑就行，不用开发板。macOS 尚未验证。先给自己留 15 分钟，装不完就停。试试[半加器](https://juwazaton-lgtm.github.io/hdl-labkit/zh/#start)，说说“我做到哪一步、哪里看不懂”就够了。无需交作业、发截图或点 Star。请不要发姓名、学号、学校或课程代码。公开反馈完全自愿。

### Want to try a half-adder lab without a board?

I maintain HDL LabKit and would like to hear from students starting digital logic, EDA, Verilog or FPGA work. Try the [half-adder](https://juwazaton-lgtm.github.io/hdl-labkit/#start) on Windows or Ubuntu. macOS is unverified. Set aside 15 minutes and stop whenever you want, even during setup. How far did you get, and what was unclear? No assignment, screenshot, star or public report required. Please leave out names, student IDs, school details and coursework.
