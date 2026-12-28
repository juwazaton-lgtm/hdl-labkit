# 4-to-1 multiplexer · 四选一多路选择器

[All labs · 实验目录](../README.md) · [RTL](mux4.v) · [Testbench · 自检](tb.v) · [Manifest](lab.json)

## Principle · 电路原理

The four data inputs share a bus, data[3:0]. In the first stage sel[0] picks
one bit from each pair. In the second stage sel[1] picks the low or high pair.
There is no clock or stored state.

四个单比特输入组成 data 总线。先用 sel 的低位分别在两组输入中二选一，
再用高位从两组结果中选一路。整个电路由三个二选一选择器构成。

| sel | 00 | 01 | 10 | 11 |
| --- | --- | --- | --- | --- |
| y | data[0] | data[1] | data[2] | data[3] |

## Simulate · 运行与读图

From the repository root, use a fresh output filename. GTKWave is optional.
在仓库根目录运行，每次导出使用新文件名。最后一条命令需另装 GTKWave。

```sh
hdl-labkit run examples/mux4/lab.json
hdl-labkit run examples/mux4/lab.json --json --vcd mux4.vcd
gtkwave mux4.vcd
```

![First four words and all selector values · 前四个数据字及各选择码](waveform.svg)

The bench checks all 16 data words at all four addresses against direct
bit indexing. This includes 0000, 1111 and both end channels. The plot shows
0–16 ns of 64 ns. For data = 1010 the first four outputs read 0, 1, 0, 1.

每 1 ns 切换选择码，每 4 ns 换一组输入。自检台逐一核对全部 64 种组合。
图中数据按高位在左显示，选择从最右一位开始。8–12 ns 的 1000 只在 sel 为 11 时输出 1。

## Try it · 练习

1. For data = 0100, which address yields 1? 输入 0100 时，选择码取多少能输出 1？
2. Can 1111 expose swapped channels? 全 1 输入能发现通道接反吗？

<details>
<summary>Reference answers · 参考解答</summary>

1. sel = 10 selects data[2]. 选择第 2 位，即二进制地址 10。
2. No. Drive a single one and scan all addresses. 不能。只让一路为 1，遍历选择码，检查高电平所在的位置。

</details>
