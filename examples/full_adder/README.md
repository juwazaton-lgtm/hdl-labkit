# One-bit full adder · 一位全加器

**Goal · 目标** Separate carry generation from propagation. / 区分进位产生与传递。

![full_adder · 电路结构](circuit.svg)

**RTL** Follow `propagate ^ cin` through the second XOR. Repeated input labels denote one net. / 同名输入相连，第二个异或门把传入进位计入和。

**Icarus 13.0 · PASS · exit 0** All eight triples passed, including 111 → 11. / 八组输入均通过，111 对应进位和本位和都为 1。

**Common mistake · 易错点** Omitting the propagate term loses the carry for 011. / 漏掉传递项会丢失 011 的进位。

[All labs · 实验目录](../README.md) · [RTL](full_adder.v) · [Testbench · 自检](tb.v) · [Manifest](lab.json)

## Principle · 电路原理

Add two bits and a carry from the previous column. The first XOR makes
`propagate = a ^ b`. A second XOR combines that bit with cin to form sum.
Two AND gates and an OR implement `cout = (a & b) | (propagate & cin)`.
The two-bit result is read in the order **cout, sum**.

先把 a、b 异或，再与低位送来的 cin 异或，得到本位和 sum。
两输入都为 1 时，本位自己产生进位。两输入相异时，本位会把 cin 传给高位。
将 cout 放在高位，sum 放在低位，两位合起来就是三个位的算术和。

| a b | cin = 0 → cout sum | cin = 1 → cout sum |
| --- | --- | --- |
| 00 | 00 | 01 |
| 01 | 01 | 10 |
| 10 | 01 | 10 |
| 11 | 10 | 11 |

## Simulate · 运行与读图

From the repository root, use a fresh output filename. GTKWave is optional.
在仓库根目录运行，每次导出使用新文件名。最后一条命令需另装 GTKWave。

```sh
hdl-labkit run examples/full_adder/lab.json
hdl-labkit run examples/full_adder/lab.json --json --vcd full_adder.vcd
gtkwave full_adder.vcd
```

![All eight input combinations · 全部八组输入及和与进位](waveform.svg)

The full 0–8 ns trace steps through all eight input triples, including 000
and 111. The bench zero-extends the operands and checks the arithmetic result
after each 1 ns interval. At 3–4 ns, 011 gives 10. At 7–8 ns, 111 gives 11.

自检台把三个输入各扩展到两位，用加法独立核对门电路。图中每组保持 1 ns。
对比 3–4 ns 和 7–8 ns，两段都有进位，只有后一段 sum 为 1。

## Try it · 练习

1. Hold a = 1 and b = 0. What follows cin? 固定 a 为 1、b 为 0，哪个输出跟随 cin？
2. How would you add 11 and 01 in binary? 两个全加器怎样计算二进制 11 加 01？

<details>
<summary>Reference answers · 参考解答</summary>

1. cout follows cin and sum inverts it. cout 等于 cin，sum 与 cin 相反。
2. Set the low cin to 0 and feed its cout to the upper cin. The result is 100. 低位 cin 接 0，低位 cout 接高位 cin，两位和均为 0，最终进位为 1。

</details>
