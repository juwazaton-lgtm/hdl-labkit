# HDL LabKit v0.3.0 · Community copy / 推广文案

For maintainer review only. No publication is scheduled. 仅供维护者审阅，未安排对外发布。

## English · For a student or FPGA group

Can you find two copies of 101 in 10101? Run the sequence detector in HDL LabKit v0.3.0 and place the two cursors on the first two rising edges of `detected`. They are 20 ns apart. Which input bit did the matches share?

The eight original Verilog labs run locally with Python 3.10+ and Icarus Verilog. Try a half-adder, follow a counter through reset or create a four-bit comparator in the editor. The Tk desktop includes a VCD viewer. No FPGA board required. MIT licensed. Tested on Windows and Ubuntu. macOS remains unverified.

[Download v0.3.0](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.3.0) · [Quick start](https://github.com/juwazaton-lgtm/hdl-labkit#quick-start) · [Waveform screenshot](https://github.com/juwazaton-lgtm/hdl-labkit/blob/main/docs/gui/waves.png)

## 中文 · 面向学生和 FPGA 初学者

在 10101 里能找到几次 101？打开 HDL LabKit v0.3.0，运行序列检测实验，用内置波形查看器的双游标量一量。前两个检测脉冲的上升沿相隔 20 ns。两次匹配共用了哪一位？

八个原创 Verilog 实验都带自检。在本机准备 Python 3.10+ 和 Icarus Verilog，就能从半加器开始，观察计数器复位，再用 Tk 桌面编辑器创建四位比较器。无需开发板。项目采用 MIT 许可证，已在 Windows 和 Ubuntu 验证，macOS 尚未验证。

[下载正式版](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.3.0) · [中文入门](https://github.com/juwazaton-lgtm/hdl-labkit/blob/main/docs/README.zh-CN.md) · [查看实测波形](https://github.com/juwazaton-lgtm/hdl-labkit/blob/main/docs/gui/waves.png)

## Teaching note · 教师交流

Ask the class to predict when a synchronous counter clears. In the bundled lab, reset rises at 60 ns, but the count holds until the 65 ns clock edge. Use the waveform to explain the gap, then have students change a comparator and trace a failed test to its cause. The bilingual lesson plan fits 45–90 minutes.

同步复位已经拉高，计数器为什么还没清零？让学生先预测，再看实测波形。复位在 60 ns 拉高，计数器到 65 ns 时钟上升沿才清零。接着修改比较器，练习从自检失败追溯原因。双语教案可安排 45–90 分钟。

[Lesson plan / 教案](https://github.com/juwazaton-lgtm/hdl-labkit/blob/main/docs/TEACHING.md) · [Voluntary feedback / 自愿反馈](https://github.com/juwazaton-lgtm/hdl-labkit/blob/main/docs/FEEDBACK.md)
