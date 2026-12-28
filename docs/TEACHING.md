# 从真值表到状态机 · A first Verilog lab

面向电子信息、数字电路和 FPGA 初学者。目标是读懂输入、时钟、状态与输出之间的关系。
这里运行的是行为仿真。上板还需单独完成综合、引脚约束和时序检查。

[中文安装](README.zh-CN.md) · [English setup](GUIDE.md#quick-start) · [实验源码](../examples/)

准备 Python 3.10+、Icarus 和已安装的 HDL LabKit。在解压后的源码包或仓库根目录工作。
先预测结果，再运行，最后对照波形解释。只运行可信的本地 HDL。目标目录须支持硬链接。
每次重跑选新文件名。GTKWave 需另装。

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
The repository-only demo script is separate from `python scripts/render_waveforms.py`, which regenerates the five additional plots.
