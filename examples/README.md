# Verilog lab catalog · Verilog 实验目录

This checkout has eight labs. The original v0.1.0 archive has only the half-adder,
counter and sequence detector. Use the v0.3.0 candidate with the CLI or GUI
for the five additional labs.

当前源码包含八个实验。历史 v0.1.0 发行包只含半加器、计数器和序列检测器。
安装 v0.3.0 候选 wheel 后，在解压的源码包根目录启动 GUI 或使用 CLI。

| Order · 顺序 | Lab · 实验 | Predict before running · 先想一想 |
| --- | --- | --- |
| 1 | [Half-adder · 半加器](half_adder/README.md) | When is carry high? 什么时候进位？ |
| 2 | [Full adder · 全加器](full_adder/README.md) | When does carry propagate? 何时传递进位？ |
| 3 | [Multiplexer · 四选一](mux4/README.md) | Which bit reaches y? 哪一位到达输出？ |
| 4 | [Counter · 计数器](counter/README.md) | What follows 11? 计数何时回绕？ |
| 5 | [Shift register · 移位寄存器](shift_register/README.md) | Which bit falls off? 哪一位会被移出？ |
| 6 | [Clock divider · 时钟分频器](clock_divider/README.md) | Is duty always 50%? 高低电平一定等长吗？ |
| 7 | [PWM generator · PWM 发生器](pwm/README.md) | When does duty change? 新占空比何时生效？ |
| 8 | [101 detector · 101 序列检测器](fsm/README.md) | Can matches overlap? 两次匹配能重叠吗？ |

## Run · 运行

[Demo and lesson plan · 演示与教案](../docs/TEACHING.md#demo) · [Setup](../docs/GUIDE.md#platform-setup) · [中文安装](../docs/README.zh-CN.md)

Use Python 3.10+ and Icarus Verilog. Run from the repository root with the CLI
installed. Each testbench has its own tb module. Use one manifest at a time.
Run only trusted local HDL.

准备 Python 3.10+、Icarus Verilog 和 HDL LabKit。各实验都有名为 tb 的测试顶层，
请在仓库根目录逐个运行清单。只运行可信的本地 HDL。

```sh
hdl-labkit doctor
hdl-labkit run examples/full_adder/lab.json
hdl-labkit run examples/mux4/lab.json --json
hdl-labkit run examples/pwm/lab.json --json --vcd pwm.vcd
```

Look for `LABKIT_PASS` or JSON status `pass` and exit code 0. For export,
choose a fresh filename on a filesystem with hard links. Open the VCD in
GTKWave, expand tb, add the signals shown and zoom to the indicated interval.

成功时终端出现 `LABKIT_PASS` 或 JSON 状态 pass，退出码为 0。
目标目录须支持硬链接，每次导出使用新文件名。在 GTKWave 中展开 tb，
添加图中同名信号，缩放到注明的时间范围。x 代表未知值。

## Reproduce · 复现波形

Run [the renderer](../scripts/render_waveforms.py) with
`python scripts/render_waveforms.py` from the repository root. It uses the
installed CLI and temporary VCDs to regenerate seven SVGs. Run each lesson's
export command to keep its full trace.

从根目录执行上述脚本会用真实仿真结果更新七张教学图。如需保留完整波形，
请用各实验的导出命令。VCD 的时间单位为 1 ps，图中按 ns 标注。
功能仿真不代表 FPGA 的实际传播延迟。
