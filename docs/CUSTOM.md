# Build a four-bit comparator · 自定义四位比较器

[Desktop](GUI.md) · [桌面指南](GUI.zh-CN.md) · [Teaching guide](TEACHING.md)

Use a checkout containing the editor. In a fresh environment with Tk and Icarus,
run `python -m pip install .` at the repository root, then `hdl-labkit-gui`.
The released v0.2.0 wheel predates the editor. macOS remains unverified.

请使用含编辑器的源码，在带 Tk 和 Icarus 的新虚拟环境中，从仓库根目录运行
`python -m pip install .`，再启动 `hdl-labkit-gui`。v0.2.0 正式包不含编辑器。
macOS 尚未验证。

![Windows Tk editor showing the actual comparator bench · 比较器自检代码实拍](gui/editor.png)

## Start a project · 建立工程

Choose **New**, enter **1**, name the folder `comb` and choose a local parent
directory. Use a fresh name. Choose 2 for a synchronous toggle with enable or
3 for an empty design with a deliberate failing check. The editor opens without
running anything.

点击 **新建**，输入 **1**，目录名填 `comb`，选择本地父目录。必须使用新目录名。
选 2 创建带使能的同步翻转器，选 3 创建空白设计，自检故意失败，等待你补充。
打开编辑器不会执行代码。

| File · 文件 | Purpose · 用途 |
|---|---|
| `compare4.v` | Unsigned greater, equal and less outputs · 四位无符号数比较，三个输出互斥 |
| `tb.v` | Two loops check 16 × 16 pairs, one nanosecond each · 双循环穷举，每组等待 1 ns |
| `lab.json` | Simulation top, ordered inputs and defaults · 仿真顶层、文件顺序及默认配置 |
| `README.md` | Instructions in the project folder · 工程目录内的运行说明 |

Select **lab.json** to configure the project. Save with **Ctrl+S**. Changing
`name` changes the display name, leaving the directory in place. Keep `top`
consistent with the testbench module and `vcd` with its dump filename.
The GUI reads `timeout` in seconds per stage. CLI users still pass `--timeout`.

选择 **lab.json** 编辑配置，按 **Ctrl+S** 保存。`name` 仅改变显示名。
`top` 须与测试平台模块名一致，`vcd` 须与波形文件名一致。
`timeout` 是 GUI 每阶段的默认秒数，范围 1–300。命令行仍使用 `--timeout`。

```json
{
  "name": "comb",
  "top": "tb",
  "sources": ["compare4.v", "tb.v"],
  "timeout": 15,
  "vcd": "trace.vcd"
}
```

## Predict, break, repair · 预测、改错、修复

1. Read both sources. Click **Back to simulator**, confirm trust only after
   review, then **Run simulation**. Expect PASS. Check the JSON tab for
   `schema_version` 1, `status` pass and `exit_code` 0.
   审阅两个源文件，点击 **返回仿真**，确认可信后运行。应显示 PASS，在 JSON 页核对上述字段。
2. Choose **Edit**. In `compare4.v` change `assign greater = a > b;` to
   `assign greater = a >= b;`. Save, return, review and confirm trust again.
   Predict which pair fails first. Run. For a = b = 0 the actual output is
   110, expected 010. The run returns FAIL, exit 1. Click **Edit** to locate
   the assertion in `tb.v`. The fault is in the design.
   点击 **编辑**，按上述方式把大于改成大于等于。保存并返回，重新审阅和确认后运行。
   首组输入就会同时置位“大于”和“等于”。再次编辑时，定位到的是发现错误的断言，
   请回到设计文件修复比较表达式。
3. Restore `>`, save and return. Choose **Export VCD…** with a new filename,
   confirm trust and run. After PASS choose **View trace**, display
   `tb.a`, `tb.b`, `tb.greater`, `tb.equal` and `tb.less`. Set DEC and zoom.
   At 16 ns the inputs are 1 and 0, so only greater is high. At 17 ns they
   are equal. The run ends at 256 ns.
   改回严格大于，保存返回。选择 **导出 VCD…** 并指定新文件名，确认后运行。
   PASS 后点击 **查看波形**，选择上述信号，切换 DEC 并放大。
   16 ns 时只有“大于”为高，17 ns 时只有“等于”为高，仿真在 256 ns 结束。

## Boundaries · 使用边界

- **Open lab.json** then **Edit** changes the original on explicit save.
  **Import** copies the listed sources, manifest settings and README to a new
  directory. Review include files separately. Other dependencies are not copied.
  **打开 lab.json** 后点 **编辑** 会在保存时写回原工程。**导入** 复制清单所列源码、
  配置及说明到新目录。其他依赖不会复制，请另行审阅包含文件。
- **New file** creates an empty file immediately. Add it to `sources` to compile.
  Use **Open file** inside the project. Save or discard edits before switching,
  or cancel to stay. **新建文件** 会立即创建空文件，需将相对路径加入 `sources`
  才参与编译。**打开文件** 限工程内。切换时可保存、放弃或取消。
- Use UTF-8, at most 256 KiB per file and 1–32 .v or .sv sources. Use forward
  slashes and simple names. Links, traversal and changed-on-disk content are refused.
  Highlighting is basic, limited to 64,000 characters and 2,500 matches.
  每文件最多 256 KiB，使用 UTF-8、正斜杠和简洁文件名，支持 1–32 个 .v 或 .sv 源文件。
  拒绝链接、越界和覆盖外部改动。基础高亮限 64000 字符、2500 个匹配项。
- Only exact listed paths with Icarus line numbers are used for navigation.
  Check the original log otherwise. No automatic uploads. HDL can access local
  resources. A timeout cannot isolate it. Avoid concurrently changing project
  paths. Only simulate reviewed, trusted HDL.
  只按已列出的文件路径和明确行号定位，否则请查看原始日志。工具不会自动上传。
  HDL 可访问本地资源，超时不是沙箱。请避免并发更换工程路径，只运行审阅过的可信代码。
