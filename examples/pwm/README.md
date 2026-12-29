# PWM generator · 脉宽调制发生器

**Goal · 目标** Relate frame length to pulse width. / 区分帧长和高电平宽度。

![pwm · 电路结构](circuit.svg)

**RTL** `active_duty <= duty` samples the request at phase zero. / 第零拍直接判断新请求，后续拍使用锁存值。

**Icarus 13.0 · PASS · exit 0** The 260 ns change produces a 335–405 ns high interval. / 260 ns 的请求在下一帧产生 70 ns 高电平。

**Common mistake · 易错点** Using `<=` instead of `<` in the phase comparison extends short pulses. / 比较条件误写成小于等于会使短脉冲多一拍。

[All labs · 实验目录](../README.md) · [RTL](pwm.v) · [Testbench · 自检](tb.v) · [Manifest](lab.json)

## Principle · 电路原理

A three-bit counter wraps every eight rising edges. At phase zero the
circuit samples the four-bit duty input and registers the first output bit.
For the remaining ticks it compares phase with the saved request. A synchronous
active-high reset clears the counter, saved duty and pulse, even mid-frame.

每帧八拍。第 0 拍锁存 duty，并直接用新请求决定第一拍的输出，之后七拍
比较当前相位和已锁存的值。这样帧内改动不会切断当前脉冲。四位输入可以表示 8，
因此能输出连续高电平。大于 8 的输入同样保持整帧为高。

| duty (decimal · 十进制) | High ticks · 高电平拍数 | Duty cycle · 占空比 |
| --- | --- | --- |
| 0 | 0 | 0% |
| 1 | 1 | 12.5% |
| 4 | 4 | 50% |
| 7 | 7 | 87.5% |
| 8…15 | 8 | 100% |

## Simulate · 运行与读图

From the repository root, use a fresh output filename. GTKWave is optional.
在仓库根目录运行，每次导出使用新文件名。最后一条命令需另装 GTKWave。

```sh
hdl-labkit run examples/pwm/lab.json
hdl-labkit run examples/pwm/lab.json --json --vcd pwm.vcd
gtkwave pwm.vcd
```

![PWM frame boundaries and deferred update · 帧边界及延后生效的占空比](waveform.svg)

The plot shows 0–410 ns of 1720 ns. The clock period is 10 ns.
At 95 ns duty 4 starts a 40 ns pulse. An all-high frame starts at 175 ns.
The next frame samples 2 at 255 ns. Changing duty to 7 at 260 ns leaves
that frame unchanged. The new seven-tick pulse starts at 335 ns.

观察 255 ns 附近，前一帧末尾和下一帧开头都是高，帧边界没有下降沿。
虽然 260 ns 请求改为 7，输出仍在 275 ns 按原计划降为低。335–405 ns 才出现
七拍高电平。自检台随后在高电平期间复位，并逐拍核对 0 到 15 全部输入。

## Try it · 练习

1. What duty gives 37.5%? 怎样输出 37.5% 的占空比？
2. What is the frame rate at 16 MHz? 输入为 16 MHz 时每秒有多少帧？

<details>
<summary>Reference answers · 参考解答</summary>

1. Set duty to 3. Three of eight ticks are high. 取 3，每帧高三拍、低五拍。
2. 2 million frames per second. The rate stays fixed even at 0% or 100%. 每秒 200 万帧，即使输出为恒定电平，内部计数仍按八拍回绕。

</details>
