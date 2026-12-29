# Two-bit synchronous counter / 两位同步计数器

**Goal · 目标** Distinguish overflow from synchronous reset. / 区分溢出回绕与同步复位。

![counter · 电路结构](circuit.svg)

**RTL** `count <= count + 2'd1` keeps two bits on the rising edge. / 上升沿只保存加一结果的低两位。

**Icarus 13.0 · PASS · exit 0** Wrap at 45 ns, reset at 65 ns. / 45 ns 回绕，65 ns 复位。

**Common mistake · 易错点** Reset rises at 60 ns but count stays 01 for another 5 ns. / 复位拉高不等于立即清零。

[Catalog · 目录](../README.md) · [RTL](counter.v) · [Testbench](tb.v) · [Manifest](lab.json)

![Rising edges, synchronous reset and count · 计数与复位](waveform.svg)

`hdl-labkit run examples/counter/lab.json --vcd count.vcd`

**Exercise · 练习** Which rising edge resumes counting after the second reset? / 第二次复位后在哪个沿恢复计数？

<details><summary>Answer · 答案</summary>

At 75 ns, count changes from 00 to 01. / 在 75 ns，计数从 00 变为 01。

</details>

## English

Use this lab to observe when a register changes and how a two-bit value wraps.
`counter.v` contains the DUT. `tb.v` drives the clock and checks the output.
`lab.json` lists both files and selects `tb` as the top module.

Follow the [quick start](../../README.md#quick-start) to install the wheel and Icarus.
From the unpacked source root, run the commands below. The last two commands
run the same lab in text and JSON modes.

```sh
hdl-labkit doctor
hdl-labkit run examples/counter/lab.json
hdl-labkit run examples/counter/lab.json --json
```

With active-high reset asserted, the next rising edge clears `count`.
With reset low, each rising edge adds one. The testbench samples on falling
edges and expects 0, 1, 2, 3, 0, 1. It then asserts reset between rising
edges, verifies that the count stays at 1 until the next rising edge,
and checks that counting resumes after reset.

Expect `LABKIT_PASS` and exit code 0. To try a failure, copy the lab directory,
change the increment in the copy to `2'd2`, and run the copied manifest.
Expect `expected=01 got=10` and exit code 1. Only run trusted HDL.

## 中文

本实验观察寄存器何时更新，以及两位计数器如何从 3 回到 0。
`counter.v` 是被测电路，`tb.v` 产生时钟并自动检查输出。
`lab.json` 列出两个源文件，指定顶层模块为 `tb`。

按[中文快速入门](../../docs/README.zh-CN.md)安装 wheel 和 Icarus，在解压后的源码根目录运行上面的三条命令。最后两条分别以文本和 JSON 模式运行同一实验。

复位信号高电平有效。时钟上升沿到来时，若复位有效，计数器清零，否则加 1。
测试平台在下降沿采样，依次检查 0、1、2、3、0、1。
随后在两个上升沿之间拉高复位，检查计数值能否保持为 1，直到下一上升沿才清零。
解除复位后，再检查计数是否恢复。

成功时输出 `LABKIT_PASS`，退出码为 0。想观察失败时，可复制实验目录，
将副本中的计数步长改为 `2'd2`，再运行副本的清单。
预期出现 `expected=01 got=10`，退出码为 1。只运行可信的 HDL 代码。
