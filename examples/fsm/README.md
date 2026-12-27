# Overlapping 101 detector / 可重叠的 101 序列检测器

## English

The synchronous FSM in `sequence_detector.v` samples one bit per rising
clock edge. The state records the longest suffix that could start a match.
An active-high synchronous reset clears both the state and the registered
output. Each match pulses `detected` for one cycle.

From the repository root, follow the [setup instructions](../../README.md#quick-start).
Run the self-checking testbench in `tb.v` using the supplied manifest.
For a waveform, choose a new filename and open it with GTKWave if installed.

```sh
hdl-labkit run examples/fsm/lab.json
hdl-labkit run examples/fsm/lab.json --vcd detector.vcd --json
gtkwave detector.vcd
```

Look for `LABKIT_PASS` and exit code 0. In GTKWave, expand `tb`, add
`clk`, `reset`, `bit_in` and `detected`, then add `state` under `tb.dut`.
After reset, input 10101 produces pulses at 35 and 55 ns. The final 1 of
the first match also starts the second. Reset during a partial match
cancels it. The final pulse starts at 165 ns.

| Current state / 当前状态 | Input 0 / 输入 0 | Input 1 / 输入 1 |
| --- | --- | --- |
| 0 (IDLE) | IDLE | ONE |
| 1 (ONE) | ONE_ZERO | ONE |
| 2 (ONE_ZERO) | IDLE | ONE, detected = 1 |

The table shows the next state with reset low. Only the marked transition
sets `detected`. To test the checker, copy the example and change the
`ONE_ZERO` transition on 1 to `IDLE`. The second overlapping match should
fail with exit code 1. A failed run exports no waveform.

## 中文

`sequence_detector.v` 是同步有限状态机，每个时钟上升沿采样一位。
状态记录已输入序列中能作为 101 开头的最长后缀。高电平同步复位会清除状态和输出。
上表列出复位无效时的下一状态。仅当状态为 `ONE_ZERO` 且输入为 1 时，
寄存器输出 `detected` 才会拉高一个周期。

按[中文说明](../../docs/README.zh-CN.md)安装工具，在仓库根目录执行上面的命令。
第一条通过 `lab.json` 运行自检平台 `tb.v`，成功时输出 `LABKIT_PASS`，退出码为 0。
第二条将波形导出到新文件，并输出 JSON。已安装 GTKWave 时可用第三条打开波形。

在 GTKWave 中展开 `tb`，加入 `clk`、`reset`、`bit_in`、`detected`，
再从 `tb.dut` 加入 `state`。复位后输入 10101，35 ns 和 55 ns 应各出现一个脉冲。
第一次匹配的末位 1 同时是第二次匹配的首位。匹配途中复位会清除已记录的前缀。
最后一个脉冲始于 165 ns。

可复制实验目录，将副本中 `ONE_ZERO` 收到 1 时的下一状态改成 `IDLE`。
此时会漏掉第二次重叠匹配，自检失败，退出码为 1，且不会导出波形。
