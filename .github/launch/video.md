# 90 秒录屏脚本 / 90-second walkthrough

录制前按[中文入门](https://juwazaton-lgtm.github.io/hdl-labkit/zh/#start)安装 v0.3.0、Icarus 和 Tk。运行 `hdl-labkit doctor`，再运行 `hdl-labkit-gui`。准备空目录，检查源码后才勾选信任。超时不能隔离恶意 HDL。
Follow [setup](https://juwazaton-lgtm.github.io/hdl-labkit/#start) on Windows or Ubuntu. Use a clean workspace, review the HDL before trusting it and record a single language per take. macOS 尚未验证 / unverified.

| 时间 | 画面 / Action | 中文旁白 | English voice-over |
|---|---|---|---|
| 00–08 | 半加器 / Select half_adder | 两个 1 相加，为什么和位是 0？先猜一下进位。 | Add two ones. Why is the sum bit zero? Predict the carry. |
| 08–22 | 导出 / Choose a fresh half.vcd, confirm trust, run, show PASS and JSON status | 让测试平台核对四种输入。通过后，打开刚导出的波形。 | The testbench checks four cases. Once it passes, open the waveform. |
| 22–35 | 内置查看器 / Inspect a, b, sum, carry at 3 ns | 两个输入都是 1。进位 1，和位 0，合起来是二进制的 10。 | Both inputs are high. Carry one, sum zero. Together they read binary ten. |
| 35–48 | 切换实验 / Select fsm, export fresh detector.vcd, trust, run and view tb.detected | 再看 10101。中间的 1 可以用两次。 | Now look at 10101. The middle one belongs to both matches. |
| 48–61 | 放大 / Zoom, left-click A at 35 ns, right-click B at 55 ns, then move B to 45 ns | 两次上升沿相隔 20 纳秒。移到第一个下降沿，脉宽只有 10 纳秒。 | Rising edges are 20 nanoseconds apart. Move B to the first falling edge. The pulse lasts ten. |
| 61–75 | 新建 / Create compare_demo from combinational template, inspect tb and run | 新建四位比较器，两个输入各有 16 个取值，逐一检查 256 种组合。 | Create a four-bit comparator. Sixteen values per input give 256 pairs. |
| 75–86 | 在新工程中 / Change `a > b` to `a >= b`, save and run. Show FAIL. Undo the change, save, rerun. | 把大于改成大于等于。相等时检查失败。改回去，再看通过。 | Include equality by mistake. Equal inputs fail. Restore the strict comparison and run again. |
| 86–90 | 官网 / Show the project URL | 你在哪一步停住了？ | Which step made you pause? |

只录应用内容，隐藏文件对话框、绝对路径、通知与账号。可剪掉等待时间并标注剪辑。保留真实结果，读数不符时停录排查。
Crop to the app, exclude file dialogs and logs with paths, caption any cuts and keep real outcomes. If a reading differs, stop and investigate. This is a script, not a recorded user session.
