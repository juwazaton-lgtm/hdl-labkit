# 从真值表到状态机 · A first Verilog lab

面向电子信息、数字电路和 FPGA 初学者。目标是读懂输入、时钟、状态与输出之间的关系。
这里运行的是行为仿真。上板还需单独完成综合、引脚约束和时序检查。

[中文安装](README.zh-CN.md) · [English setup](GUIDE.md#quick-start) · [实验源码](../examples/)

准备 Python 3.10+、Icarus 和已安装的 HDL LabKit。在解压后的源码包或仓库根目录工作。
先预测结果，再运行，最后对照波形解释。只运行可信的本地 HDL。目标目录须支持硬链接。
每次重跑选新文件名。GTKWave 需另装。

## Demo

**Find the shared 1 · 找出共用的 1** — Windows, Python 3.14.11, Tk 9, Icarus 13.0, HDL LabKit v0.2.0.

![FSM selection, trusted export, running, PASS, JSON and the exported VCD in GTKWave · 从实验选择到查看波形](media/fsm-demo.gif)

Six real window captures from one run, held for reading. Folder prefixes are hidden.
The GTKWave layout includes the internal state. Times in the trace are simulation times.
同一次运行的六帧窗口截图延长了停留时间，目录前缀已隐藏。波形横轴是仿真时间。

1. Follow the [quick start](../README.md#quick-start), then run `python -m hdl_labkit.gui` from the source root.
   完成[安装](README.zh-CN.md#快速入门)，在解压后的源码根目录启动界面。
2. Select **fsm**, review [the circuit](../examples/fsm/sequence_detector.v) and [bench](../examples/fsm/tb.v).
   Choose **Export VCD** and a fresh `detector.vcd`. Confirm trust only after review.
   选中 fsm，检查源码和测试平台，选择导出到新文件，再勾选信任。
3. Click **Run simulation**. Check **PASS**, `LABKIT_PASS` and the **JSON report**.
   点击运行，核对日志和 JSON 中的 `status=pass`、`phase=simulate`、`exit_code=0` 及导出路径。
4. Open the exported file in GTKWave. Add `tb.clk`, `tb.reset`, `tb.bit_in`, `tb.dut.state` and `tb.detected`.
   Zoom to fit. 在 GTKWave 中加入上述信号，缩放到完整的 0–180 ns，核对 35、55、165 ns 三个上升沿。
   Without GTKWave use the plot in section 3. 没有查看器时可对照第 3 节实测图。

## Measure two edges · 双游标练习

Use the candidate [viewer](GUI.md#built-in-viewer) or [中文操作指南](GUI.zh-CN.md#内置查看器).
The original demo above uses GTKWave with v0.2.0. With the v0.3.0 candidate you can
replace each `gtkwave` command below with **Open VCD…**. macOS remains unverified.
原演示使用正式版和 GTKWave。候选版可在 **打开 VCD…** 中选择下方命令生成的文件。

| Experiment · 实验 | Place A and B · 选点 | Check · 验证 |
|---|---|---|
| FSM | First two rising edges of detected · 前两个检测上升沿 | 35 → 55 ns, Δt = 20 ns. Each pulse lasts 10 ns · 每个脉冲宽 10 ns |
| Counter · 计数器 | reset rises → count clears · 复位到清零 | 60 → 65 ns, synchronous reset · 同步复位 |
| Divider · 分频器 | div5 rising → falling → rising · 上升、下降、再上升 | 30 ns high / 50 ns period = 60% · 高电平占比 |
| PWM | First pulse · 首个脉冲 | 95 → 135 ns, 40 ns high / 80 ns frame · 半帧高电平 |

Ask why the first two FSM pulses are only two clocks apart. The last 1 of 101
also starts the next match. 为什么两次检测只相隔两拍？第一个 101 末尾的 1 也是下一次匹配的起点。

## Custom lab · 自定义实验

Allow 15 minutes after the adders for the [four-bit comparator](CUSTOM.md).
Ask students to predict the three flags for (0, 0), (1, 0) and (0, 1), then
run all 256 pairs. Replace strict greater with greater-or-equal in a personal
copy. Explain why the error points at the bench. Restore the design and show
the 16 ns → 17 ns transition. Collect only a redacted observation table.

加法器之后可安排 15 分钟完成[四位比较器](CUSTOM.md)。先预测三组输入，再跑 256 组自检。
在个人副本中把严格大于改成大于等于，解释为什么报错位置在测试平台。修复后观察 16 ns
到 17 ns 的变化。只提交脱敏后的观察表。

| a, b | greater, equal, less · 参考答案 |
|---|---|
| 0, 0 | 010 |
| 1, 0 | 100 |
| 0, 1 | 001 |

## Teaching plan · 课堂安排

This is a functional simulation course for beginning digital logic, EDA and Verilog students.
Use only trusted local sources. The diagrams show logic before synthesis. On clocked blocks
D denotes next values, Q the stored values and R synchronous active-high reset.
Show the chart only after students record their predictions. Windows and Ubuntu are the
tested teaching platforms. **macOS remains unverified for v0.3.0.**

结构图展示综合前的逻辑，D 表示下一拍数据，Q 表示寄存器值，R 表示高有效同步复位。
先遮住结果让学生预测，再展示实测图。建议使用 Windows 或 Ubuntu。**v0.3.0 尚未验证 macOS。**

| Course · 课程 | Suggested progression · 推荐顺序 | Evidence · 提交内容 |
| --- | --- | --- |
| Digital logic · 数字电路 | half_adder, full_adder, mux4, counter | Truth table and rollover edge · 真值表及回绕沿 |
| Verilog | counter, shift_register, fsm | Mark old and new state · 标注沿前与沿后状态 |
| EDA | half_adder, clock_divider, pwm, fsm | Match a JSON verdict to VCD measurements · 用波形测量验证自检结果 |

Use the [eight lessons](../examples/README.md) across the term. Each has an exercise with a collapsible answer.
Pick one row above per class. Install tools before class. / 全学期按实验目录推进，每课任选一条路线，课前完成安装。每个实验均附可展开的解答。

| Minutes · 分钟 | Instructor · 教师 | Students · 学生 |
| --- | --- | --- |
| 0–5 | Demonstrate doctor and one trusted lab · 演示工具检查 | Confirm both executables · 确认两个工具 |
| 5–15 | Hide outputs and trace one input · 遮住输出推演一组输入 | Predict a table row or edge · 写出预测 |
| 15–30 | Explain the self-check and JSON phase · 讲解自检和阶段 | Run and export VCD · 仿真并导出波形 |
| 30–40 | Ask where output changes · 追问变化时刻 | Annotate one interval with units · 标注区间与单位 |
| 40–45 | Collect exit tickets · 收取课堂作业 | Submit prediction, evidence and explanation · 提交预测、证据与解释 |
| 45–60 | Optional second lab · 选做第二个实验 | Compare two circuits · 比较两种电路 |
| 60–80 | Ask for a counterexample · 要求举反例 | Solve an exercise, then reveal the answer · 先作答再核验 |
| 80–90 | Review a mismatch · 讲评差异 | Explain one common mistake · 解释一个易错点 |

Stop at 45 minutes or extend to 90. Award one point each for a prediction, a timestamped observation and an RTL explanation.
45 分钟可直接收课。延长到 90 分钟时加入第二个实验。预测、带时间的观察和代码解释各 1 分。

## 1 · 半加器 / Half-adder

```sh
hdl-labkit doctor
hdl-labkit run examples/half_adder/lab.json --vcd add.vcd
gtkwave add.vcd
```

展开 tb，选中 a、b、sum、carry 并追加到波形区，缩放至全程。
[电路](../examples/half_adder/half_adder.v)直接响应输入。每 1 ns 换一组输入。

| 时间 ns | a b | sum | carry |
| --- | --- | --- | --- |
| 0–1 | 00 | 0 | 0 |
| 1–2 | 01 | 1 | 0 |
| 2–3 | 10 | 1 | 0 |
| 3–4 | 11 | 0 | 1 |

先遮住输出列。为什么最后一行的 sum 为 0？把 carry 放在高位，二进制 10 就是十进制 2。
Predict each pair of outputs. Check that twice the carry plus the sum equals a + b.

## 2 · 同步计数器 / Counter

```sh
hdl-labkit run examples/counter/lab.json --json --vcd count.vcd
gtkwave count.vcd
```

添加 clk、reset、count，找出[计数器](../examples/counter/README.md)的上升沿。
35 ns 计数为 11，45 ns 回到 00。60 ns 复位变高时，计数为何仍为 01？
同步复位要等到 65 ns 的上升沿才生效。首次复位前的 X 表示未知值。

Compare 60 ns with 65 ns. A synchronous reset takes effect on a rising edge.
Find the earlier wrap from 3 to 0 and explain why it needs no reset.

## 3 · 重叠检测 / Overlapping matches

```sh
hdl-labkit run examples/fsm/lab.json --json --vcd detector.vcd
gtkwave detector.vcd
```

![实际 VCD 中的时钟、复位、串行输入和检测结果](media/fsm.svg)

在 tb 添加图中四个信号，另在 dut 中添加 state。沿 15、25、35、45、55 ns
的上升沿读 bit_in，得到 10101。[状态机](../examples/fsm/sequence_detector.v)
检测到 101 后保留末尾的 1，因此 detected 在 35–45、55–65 ns 分别有效。
检查 95 ns 的复位如何打断另一次匹配，再找出 165–175 ns 的第三个脉冲。

Sample bit_in at rising edges. Mark the shared bit in the first two matches.
Use the [testbench](../examples/fsm/tb.v) to explain why reset interrupts a partial match.

## More experiments · 进阶路线

Use the [eight-lab catalog](../examples/README.md) or [desktop](GUI.md) to test each prediction.
Start with the half-adder, then add carry-in and select one of four inputs.
Compare a shift register with a counter. Measure a five-way division and an eight-tick PWM frame.

从半加器过渡到全加器，预测 cin 的作用，再用 mux4 追踪数据来源。
比较计数器与移位寄存器的保持条件。在五分频中数高低电平拍数，
在 PWM 实验观察帧中途修改占空比的效果。最后用 FSM 验证重叠检测。
各实验的时序图和练习见[目录](../examples/README.md)。

## 课堂检查 / Check your reasoning

每组提交一张预测表、一段已脱敏的波形和一句解释。只记录亲自观察到的结果。
若结果不符，先看 JSON 的 phase 和 exit_code。返回 1 时排查编译或仿真，
返回 2 时检查工具、配置、超时和导出路径。参见[排错指南](GUIDE.md#troubleshooting)。

Compare your prediction with one observed edge. Record tool versions and explain any mismatch.
A passing self-check covers only the testbench cases.

## Reproduce

From a repository checkout with the CLI and Icarus on PATH, run
`python .github/scripts/render_demo.py`. The script runs the three introductory labs in a fresh
temporary directory. It displays relative commands, the actual pass marker and selected
JSON fields. It plots four scalar signals from the FSM VCD at 1 ps resolution with
time labels in ns. The initial unknown is marked x. Review both files in docs/media.
The repository-only demo script is separate from `python scripts/render_waveforms.py`, which regenerates the seven other VCD plots.
