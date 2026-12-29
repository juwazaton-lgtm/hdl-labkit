# Voluntary trial · v0.2.0 自愿试用

Download the three [v0.2.0 assets](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.2.0) together. Keep the old installation separate.
[English setup and checksum commands](GUIDE.md#quick-start) · [中文环境与校验](README.zh-CN.md#快速入门)

1. Create a fresh virtual environment. Install Icarus and check the wheel and source hashes
   against SHA256SUMS.txt and the build record. 使用新虚拟环境，确认两个包和校验清单来自同一构建。
2. Run the commands below from the download folder. 在保存三个正式版附件的目录运行以下命令。

```sh
python -m pip install --no-index --no-deps ./hdl_labkit-0.2.0-py3-none-any.whl
python -m pip check
tar -xf hdl_labkit-0.2.0.tar.gz
cd hdl_labkit-0.2.0
hdl-labkit doctor
hdl-labkit run examples/half_adder/lab.json
hdl-labkit run examples/pwm/lab.json --json --vcd trial.vcd
python -m hdl_labkit.gui
```

3. Expect both tools, LABKIT_PASS, a JSON pass and a nonempty trace. Use a new filename
   for each export. 记录实际结果，已有波形请换名，不要覆盖。没有 Tk 时可只试用 CLI。
4. In the [GUI](GUI.md), check that eight labs appear. Review the sources, confirm trust,
   choose a new VCD path and run a lab. Compare the log and JSON. Try switching themes.
   [中文界面](GUI.zh-CN.md)应显示八个实验。核对波形，例如移位寄存器在 35 ns 保持 0010。
5. Return to the parent directory and run `python -m pip uninstall hdl-labkit` in
   this disposable environment. 卸载不会删除解压的实验和自己导出的波形。

Feedback is optional. Record only first-hand outcomes, including setup failures.
Use the [feedback questions](FEEDBACK.md). Public issues can be read by anyone.
Do not include personal paths, names, credentials, private HDL or raw logs.
仅反馈亲自试用的情况。记录系统、版本、耗时、最小复现步骤和期望结果。
公开前先脱敏，不愿公开时请勿创建 Issue。未经同意不要转发试用记录。
