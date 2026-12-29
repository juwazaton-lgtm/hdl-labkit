# Half-adder · 半加器

**Goal · 目标** Predict sum and carry independently. / 独立预测和与进位。

![half_adder · 电路结构](circuit.svg)

**RTL** The XOR gate computes `a ^ b`. The AND gate computes `a & b`. / 异或门求和，与门求进位。黑点表示连接，跨线处不连接。

**Icarus 13.0 · PASS · exit 0** 11 at 3 ns gives sum 0, carry 1. / 3 ns 两输入为 1，和为 0，进位为 1。

**Common mistake · 易错点** OR gives the wrong sum for 11. / 用或门代替异或门会算错 11。

[Catalog · 目录](../README.md) · [RTL](half_adder.v) · [Testbench](tb.v) · [Manifest](lab.json)

Read the output as `{carry, sum}`. Each vector lasts 1 ns. / 输出高位是进位，低位是和。每组输入保持 1 ns。

| a | b | sum | carry |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 |

From the source root use a fresh filename. / 在源码根目录使用新文件名。

```sh
hdl-labkit run examples/half_adder/lab.json --json --vcd half.vcd
```

![All four input pairs · 四组输入](waveform.svg)

**Exercise · 练习** Which vectors detect a missing carry wire stuck at zero? / 进位线恒为零时，哪组输入能发现？

<details><summary>Answer · 答案</summary>

Only 11. Verify `2 × carry + sum = a + b` in every interval. / 只有 11 能发现，逐段验证进位乘二加本位和。

</details>
