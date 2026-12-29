# Serial-in parallel-out shift register · 串入并出移位寄存器

**Goal · 目标** Predict a held value and the bit shifted out. / 判断保持值和移出的位。

![shift_register · 电路结构](circuit.svg)

**RTL** `q <= {q[2:0], serial_in}` samples old bits together. / 拼接取旧值，串行位进入最低位。

**Icarus 13.0 · PASS · exit 0** At 35 ns q holds 0010, at 65 ns it shifts to 0110. / 35 ns 保持，65 ns 移位后为 0110。

**Common mistake · 易错点** Putting serial_in on the left reverses the shift direction. / 把串行位放在拼接左端会反向移位。

[All labs · 实验目录](../README.md) · [RTL](shift_register.v) · [Testbench · 自检](tb.v) · [Manifest](lab.json)

## Principle · 电路原理

Four flip-flops share a rising-edge clock. With enable high, the old bits
q[2:0] move into q[3:1] and serial_in enters q[0]. The old q[3] drops out.
A synchronous active-high reset takes priority over enable.

四个触发器共用时钟。每个上升沿先看 reset，再看 enable。非阻塞赋值让各级
同时取到前一级的旧值，串行输入进入最低位，原最高位被移出。

| reset | enable | Next q · 下一拍 |
| --- | --- | --- |
| 1 | either · 任意 | 0000 |
| 0 | 0 | hold · 保持 |
| 0 | 1 | {q[2:0], serial_in} |

## Simulate · 运行与读图

From the repository root, use a fresh output filename. GTKWave is optional.
在仓库根目录运行，每次导出使用新文件名。最后一条命令需另装 GTKWave。

```sh
hdl-labkit run examples/shift_register/lab.json
hdl-labkit run examples/shift_register/lab.json --json --vcd shift_register.vcd
gtkwave shift_register.vcd
```

![Hold at 35 ns and reset at 75 ns · 35 ns 保持，75 ns 清零](waveform.svg)

The plot shows 0–80 ns of 170 ns. The bench changes inputs away from the rising
edge, checks for premature changes and reads q on the falling edge.
At 35 ns enable is low, so q stays 0010. At 65 ns 1011 becomes 0110.
Later checks cover runs of zeros and ones and reset while shifting.

最初的 x 在 5 ns 复位后消失。35 ns 虽然串行输入为 1，寄存器仍保持 0010。
55 ns 得到 1011，65 ns 左移并补 0，结果为 0110。75 ns 使能仍为 0，
同步复位照样清零。后续测试还检查连续输入 1 时全 1 状态能否保持。

## Try it · 练习

1. How do you load 1001 from reset? 清零后怎样装入 1001？
2. If q = 1100 and the next bit is 1, what happens? 当前为 1100，下一位是 1，结果如何？

<details>
<summary>Reference answers · 参考解答</summary>

1. Enable four rising edges with inputs 1, 0, 0, 1 in order. 使能连续四拍，依次输入 1、0、0、1。
2. With reset low, shifting gives 1001 and holding gives 1100. 不复位时，使能为 1 得到 1001，使能为 0 保持 1100。

</details>
