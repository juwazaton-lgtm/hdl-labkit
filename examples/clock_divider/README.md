# Parameterized clock divider · 参数化时钟分频器

**Goal · 目标** Measure period and duty independently. / 分别测量周期和占空比。

![clock_divider · 电路结构](circuit.svg)

**RTL** `count == DIVISOR / 2 - 1` tests the pre-edge count. / 整数除法向下取整，比较的是沿前计数值。

**Icarus 13.0 · PASS · exit 0** div5 rises at 25 and 75 ns, high for 30 ns. / 五分频周期 50 ns，高电平 30 ns。

**Common mistake · 易错点** Assuming 50% duty for odd N ignores the extra high tick. / 奇数分频时高电平多一拍。

[All labs · 实验目录](../README.md) · [RTL](clock_divider.v) · [Testbench · 自检](tb.v) · [Manifest](lab.json)

## Principle · 电路原理

Set the integer parameter DIVISOR to N ≥ 2. A modulo-N counter and an output
flip-flop share the rising clock edge. Reset clears both synchronously.
After reset, the output rises on tick floor(N/2), falls on tick N, then repeats.
Its frequency is the input frequency divided by N. For odd N the high interval
is one tick longer than the low interval.

参数 DIVISOR 默认取 6，最小为 2。计数器从 0 数到 N−1 后回绕。
输出由触发器保存，计数达到半周期和周期末尾时分别置位、清零。
低电平占向下取整的 N/2 拍，高电平占剩余拍数。只用上升沿时，奇数分频的两段不等长。

| N | Low ticks · 低电平拍数 | High ticks · 高电平拍数 | Period at 100 MHz · 输出周期 |
| --- | --- | --- | --- |
| 2 | 1 | 1 | 20 ns |
| 5 | 2 | 3 | 50 ns |
| 6 | 3 | 3 | 60 ns |
| 8 | 4 | 4 | 80 ns |

Observe divided as a data output. For slower FPGA logic, prefer a clock enable
on the original clock. 本实验观察分频输出。若让 FPGA 内一组寄存器慢速更新，
优先使用原时钟配合周期性使能。

## Simulate · 运行与读图

From the repository root, use a fresh output filename. GTKWave is optional.
在仓库根目录运行，每次导出使用新文件名。最后一条命令需另装 GTKWave。

```sh
hdl-labkit run examples/clock_divider/lab.json
hdl-labkit run examples/clock_divider/lab.json --json --vcd clock_divider.vcd
gtkwave clock_divider.vcd
```

![Even and odd division with a reset · 奇偶分频及运行中复位](waveform.svg)

The bench drives four instances and checks every cycle using the tick
remainder. The first 240 ns of 400 ns are shown. div5 rises at 25 ns and
75 ns. Reset at 210 ns cuts the high interval of div8 short at 215 ns.
The Python tests also check that 0 and 1 trigger the simulation guard.

图中 div5 在 25–55 ns 为高，55–75 ns 为低，相邻上升沿相隔 50 ns。
div8 在 205 ns 升高，210 ns 发出复位请求，直到 215 ns 才清零。
自检台还检查复位持续两拍后能否重新计数。

## Try it · 练习

1. What does N = 6 give at 48 MHz? 输入 48 MHz，六分频输出频率是多少？
2. For N = 7, how wide is the counter and what is the duty? 七分频需要几位计数器？占空比多少？

<details>
<summary>Reference answers · 参考解答</summary>

1. 8 MHz with three ticks in each half. 输出 8 MHz，高低电平各三拍。
2. Three bits cover 0…6. The duty is 4/7. 三位可表示 0 至 6，高四拍、低三拍。

</details>
