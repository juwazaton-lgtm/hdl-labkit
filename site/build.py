"""Build the project site from reviewed files only, with no network access."""
from html import escape
from pathlib import Path
from shutil import copyfile
from xml.etree import ElementTree as ET

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
OUT = ROOT / "build" / "hdl-labkit"
BASE = "https://juwazaton-lgtm.github.io/hdl-labkit/"
REPO = "https://github.com/juwazaton-lgtm/hdl-labkit"
DOC = REPO + "/blob/main/docs/"
RELEASE = REPO + "/releases/tag/v"
ASSET = REPO + "/releases/download/v0.3.0/"
LABS = [
    ("half_adder", "Half-adder", "半加器", "Trace sum and carry for all four input pairs.", "用四组输入核对和位与进位。"),
    ("full_adder", "Full adder", "全加器", "Predict how carry-in changes the result.", "预测低位进位如何影响加法结果。"),
    ("mux4", "4-to-1 multiplexer", "四选一多路选择器", "Use two select bits to route one of four inputs.", "用两位选择信号控制四路输入。"),
    ("counter", "Two-bit counter", "两位同步计数器", "Find rollover and the clock edge that clears the count.", "观察回绕，找出同步复位生效的时钟边沿。"),
    ("shift_register", "Shift register", "移位寄存器", "Follow a serial bit through shift and hold cycles.", "跟踪串行输入在移位和保持周期中的变化。"),
    ("fsm", "101 sequence detector", "101 序列检测器", "Explain why 10101 produces two matches.", "解释 10101 为什么能产生两次匹配。"),
    ("clock_divider", "Clock divider", "参数化时钟分频器", "Compare the duty cycles of odd and even divisors.", "比较奇数分频和偶数分频的占空比。"),
    ("pwm", "PWM generator", "PWM 发生器", "Measure how duty settings change pulse width.", "测量不同占空比下的脉冲宽度。"),
]
WINDOWS = r"""py -3.14 -m venv .venv
$env:Path = "$PWD\.venv\Scripts;C:\msys64\ucrt64\bin;$env:Path"
Get-FileHash *.whl,*.tar.gz"""
UBUNTU = """sudo apt-get update
sudo apt-get install -y python3 python3-venv python3-tk iverilog
python3 -m venv .venv
. .venv/bin/activate
sha256sum -c SHA256SUMS.txt"""
START = """python -m pip install --no-index --no-deps ./hdl_labkit-0.3.0-py3-none-any.whl
tar -xf hdl_labkit-0.3.0.tar.gz
cd hdl_labkit-0.3.0
hdl-labkit doctor
hdl-labkit run examples/half_adder/lab.json
hdl-labkit run examples/half_adder/lab.json --json --vcd first.vcd
hdl-labkit-gui"""


def plot():
    """Rescale the recorded 0–100 ns segment, preserving the initial X."""
    svg = ET.parse(ROOT / "docs/media/fsm.svg")
    rows = svg.findall(".//{*}polyline")
    assert len(rows) == 4
    assert "291.25,258" in rows[-1].attrib["points"] and "378.25,258" in rows[-1].attrib["points"]
    body = []
    for i in range(21):
        x = 110 + i * 25
        body.append(f'<path d="M{x} 41V289" stroke="{"#314357" if i%2 == 0 else "#203040"}"/>')
        if i % 4 == 0:
            body.append(f'<text x="{x}" y="3" text-anchor="middle">{i*5}</text>')
    for i, (row, name, color) in enumerate(zip(rows, ("clk", "reset", "bit_in", "detected"),
                                                 ("#54dfca", "#f9bc62", "#88afff", "#bb99ff"))):
        y = 74 + 60*i
        points = []
        level = y
        for point in row.attrib["points"].split():
            a, b = map(float, point.split(","))
            # render_demo.py maps 0–180 ns to x=139–922 with rows 60 units apart.
            tick = round((a - 139) / 4.35, 5)
            if tick > 100:
                points.append(f"610,{level}")
                break
            level = int(y + b - (92 + i*60))
            points.append(f"{110+int(tick*5)},{level}")
        body.append(f'<text x="13" y="{y+5}" fill="{color}">{name}</text>'
                    f'<path d="M8 {y+30}H610" stroke="#263749"/>'
                    f'<polyline points="{" ".join(points)}" stroke="{color}" stroke-width="2.6" fill="none"/>')
    return "".join(body)


def render(zh):
    def t(en, cn):
        return cn if zh else en

    lang, alt = ("zh-CN", "en") if zh else ("en", "zh-CN")
    path, other = ("zh/", "") if zh else ("", "zh/")
    prefix = "../" if zh else "./"
    title = t("HDL LabKit — Verilog labs, editor and VCD viewer", "HDL LabKit — Verilog 实验、编辑器与波形查看器")
    desc = t("Explore eight self-checking labs or build your own in the Verilog editor. Simulate locally with Icarus and measure timing with dual cursors in the VCD viewer.",
             "八个原创实验，从半加器到状态机。在 Verilog 编辑器里创建工程，运行 Icarus 仿真，用内置 VCD 查看器的双游标测量信号间隔。")
    nav = [("labs", "Labs", "实验中心"), ("start", "Quick start", "快速入门"),
           ("features", "Features", "功能展示"), ("teach", "Teaching", "教学资源"),
           ("community", "Community", "社区")]
    links = "".join(f'<a href="#{key}">{t(en, cn)}</a>' for key, en, cn in nav)

    def button(text, href):
        return f'<a class="out" href="{href}">{text} <span aria-hidden="true">↗</span></a>'

    def code(commands):
        return f'<pre tabindex="0"><code>{escape(commands)}</code></pre>'

    def lab(i, data):
        slug, en, cn, goal, aim = data
        kind = "comb" if i <= 3 else "seq"
        label = t("Combinational", "组合逻辑") if i <= 3 else t("Sequential", "时序逻辑")
        guide = f"{REPO}/blob/main/examples/{slug}/README.md"
        return f"""<article class="lab" data-group="{kind}">
        <div class="lab-top"><span>LAB {i:02}</span><small>{label}</small></div>
        <h3>{t(en, cn)}</h3><p>{t(goal, aim)}</p>
        <div class="lab-actions"><a aria-label="{t(en+' waveform', cn+'波形')}" data-lab="{slug}" href="{prefix}{slug}-wave.svg">{t('View signals','查看波形')} <span aria-hidden="true">→</span></a>
        {button(t('Tutorial','教程'), guide)}</div>
        <a class="diagram" href="{prefix}{slug}-circuit.svg"><img loading="lazy" src="{prefix}{slug}-circuit.svg" alt="{t(en+' circuit diagram', cn+'电路结构图')}"></a></article>"""

    def feature(image, en, cn, body, text, doc):
        return f"""<article class="feature"><a href="{prefix}{image}.png"><img loading="lazy" src="{prefix}{image}.png" alt="{t(en, cn)}"></a>
        <h3>{t(en,cn)}</h3><p>{t(body,text)}</p>{button(t('Follow the tutorial','操作教程'),DOC+doc)}</article>"""

    def resource(en, cn, text, goal, doc):
        return f'<article><h3>{t(en,cn)}</h3><p>{t(text,goal)}</p>{button(t("Open guide","阅读指南"),DOC+doc)}</article>'

    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<link rel="canonical" href="{BASE+path}">
<link rel="alternate" hreflang="{lang}" href="{BASE+path}">
<link rel="alternate" hreflang="{alt}" href="{BASE+other}">
<link rel="alternate" hreflang="x-default" href="{BASE}">
<meta property="og:type" content="website"><meta property="og:site_name" content="HDL LabKit">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:url" content="{BASE+path}"><meta property="og:image" content="{BASE}waves.png">
<meta property="og:image:alt" content="{t('VCD viewer with cursors 20 ns apart','双游标相隔 20 ns 的波形查看器')}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{prefix}mark.svg"><link rel="stylesheet" href="{prefix}style.css">
<script src="{prefix}app.js" defer></script>
</head>
<body id="home"><a class="skip" href="#main">{t('Skip to content','跳到正文')}</a>
<header><div class="wrap bar">
<a href="#home" class="brand"><img alt="" src="{prefix}mark.svg" width="35" height="35">HDL LabKit</a>
<nav id="nav" aria-label="{t('Main','主导航')}">{links}<a class="mobile-git" href="{REPO}">GitHub ↗</a></nav>
<div class="tools"><a id="lang" hreflang="{alt}" lang="{alt}" href="{prefix+other}index.html">{t('中文','EN')}</a>
<button id="theme" aria-label="{t('Light theme','浅色主题')}" aria-pressed="false">
<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><g class="sun"><circle cx="12" cy="12" r="4"/><path d="M12 1v3m0 16v3M1 12h3m16 0h3M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2"/></g><path class="moon" d="M21 14A9 9 0 1 1 10 3a8 8 0 0 0 11 11Z"/></svg></button>
<a href="{REPO}" class="git">GitHub ↗</a><button id="menu" aria-controls="nav" aria-expanded="false" aria-label="{t('Menu','菜单')}">☰</button></div>
</div></header>
<main id="main">
<div class="hero"><div class="wrap intro">
<div class="lead"><a class="version" href="#versions"><i></i>v0.3.0 <b>/</b> {t('MIT licensed','MIT 开源')}</a>
<h1>{t('Learn Verilog.','学 Verilog，')}<br><em>{t('See every edge.','读懂每个边沿。')}</em></h1>
<p>{desc}</p>
<div class="actions"><a class="primary" href="{RELEASE}0.3.0"><svg width="19" height="19" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2v13m-5-5 5 5 5-5M3 16v5h18v-5"/></svg>{t('Download','下载')} v0.3.0</a><a class="secondary" href="#start">{t('Quick start','快速入门')} →</a></div>
<div class="system">Python 3.10+ <b>·</b> Icarus Verilog <b>·</b> {t('No board required','无需开发板')}</div></div>
<figure class="scope"><figcaption><span><img src="{prefix}mark.svg" alt="" width="23" height="23">fsm.vcd</span>
<a href="{prefix}fsm-wave.svg">{t('Full trace','完整波形')} ↗</a></figcaption>
<svg class="trace" viewBox="0 -15 640 319" role="img" aria-label="{t('First 100 ns of the 101 detector. Output rises at 35 and 55 ns.','101 检测器前 100 ns，输出在 35 和 55 ns 上升。')}">
<text x="13" y="3">ns</text>{plot()}
<text x="117" y="251" fill="#bb99ff">X</text>
<rect x="285" y="40" width="100" height="244" fill="#43e0c4" opacity=".07"/>
<path d="M285 38V290M385 38V290" stroke="#f5ce79" stroke-width="1.6" stroke-dasharray="5 4"/>
<path d="M285 24h100" stroke="#f5ce79"/>
<g fill="#f5ce79"><rect x="273" y="12" width="24" height="25" rx="4"/><rect x="373" y="12" width="24" height="25" rx="4"/></g>
<g fill="#101d2b" text-anchor="middle"><text x="285" y="30">A</text><text x="385" y="30">B</text></g>
</svg>
<div class="measure"><span>A <strong>35 ns</strong></span><span>B <strong>55 ns</strong></span><span>Δt <strong>20 ns</strong></span></div></figure>
</div></div>
<section class="wrap" id="labs"><div class="section-head"><div><div class="kicker">{t('Experiment library','实验中心')}</div>
<h2>{t('Eight digital circuits','八个原创数字电路实验')}</h2></div>
<div class="filters" role="group" aria-label="{t('Filter labs','筛选实验')}">
<button data-filter="all" aria-pressed="true">{t('All','全部')} 8</button>
<button data-filter="comb" aria-pressed="false">{t('Combinational','组合逻辑')} 3</button>
<button data-filter="seq" aria-pressed="false">{t('Sequential','时序逻辑')} 5</button></div></div>
<div class="cards">{''.join(lab(i, data) for i,data in enumerate(LABS,1))}</div>
<dialog aria-labelledby="wave-title"><div class="section-head"><h3 id="wave-title"></h3><form method="dialog"><button aria-label="{t('Close','关闭')}">×</button></form></div><a id="wave-link"><img id="wave" alt=""></a><a id="tutorial" class="out">{t('Open tutorial','打开教程')} ↗</a></dialog>
</section>
<section class="wrap" id="start"><div class="kicker">{t('Quick start','快速入门')}</div><h2>{t('Simulate a half-adder','运行半加器实验')}</h2>
<div class="steps"><div><h3>01 ／ {t('Download and verify','下载与校验')}</h3>
<p>{t('Save all three release files in an empty folder. Select your OS below. Compare both SHA256 digests with the published values before installation.','把三个正式附件保存到同一空目录。选择系统，安装前核对两个文件的 SHA256 摘要。')}</p>
<div class="downloads">{button(t('Python wheel','安装包 wheel'), ASSET+'hdl_labkit-0.3.0-py3-none-any.whl')}
{button(t('Labs and lessons','实验及教材'),ASSET+'hdl_labkit-0.3.0.tar.gz')}
{button('SHA256SUMS.txt',ASSET+'SHA256SUMS.txt')}
{button(t('Published hashes','正式版摘要'), DOC+'RELEASE-0.3.0.md')}</div>
<p>{t('Use Python 3.10+ and trusted local HDL. A timeout is not a sandbox.','使用 Python 3.10+，仅运行可信本地 HDL。超时限制不是安全沙箱。')}</p></div>
<div class="commands"><div class="filters" role="group" aria-label="{t('Operating system','操作系统')}"><button data-os="win" aria-pressed="true">Windows</button><button data-os="linux" aria-pressed="false">Ubuntu</button></div>
<div id="win"><p>{t('Install Python with Tk. Run this in the MSYS2 UCRT64 terminal.','安装带 Tk 的 Python。在 MSYS2 UCRT64 终端运行下方命令。')}</p>
{code('pacman -S --needed mingw-w64-ucrt-x86_64-iverilog')}<p>{t('In PowerShell, adapt the Python version and MSYS2 path.','在 PowerShell 中按需调整 Python 版本及 MSYS2 路径。')}</p>{code(WINDOWS)}</div>
<div id="linux"><p>{t('In the download folder, open a terminal.','在下载目录打开终端。')}</p>{code(UBUNTU)}</div>
{button(t('Platform instructions','系统安装详解'),DOC+t('GUIDE.md#platform-setup','README.zh-CN.md#准备环境'))}</div>
<div><h3>02 ／ {t('Run and inspect','运行与观察')}</h3><p>{t('Keep the same terminal open. Look for LABKIT_PASS and JSON status pass. In the desktop select Open VCD… and first.vcd. At 3 ns both inputs are 1. The sum is 0 and carry is 1. Use a fresh filename on each run.','保持同一终端，确认出现 LABKIT_PASS 及 JSON 状态 pass。点击“打开 VCD…”选择 first.vcd。3 ns 时两输入均为 1，和为 0，进位为 1。重跑请换新文件名。')}</p></div>
<div>{code(START)}</div></div></section>
<section class="wrap" id="features"><div class="kicker">{t('Desktop features','功能展示')}</div><h2>{t('From source to signal','从源码到波形')}</h2><div class="pair">
{feature('waves','Measure with two cursors','双游标测量','Filter signals and compare buses. In the 101 detector, the middle bit of 10101 belongs to both matches.','筛选信号，对比总线。观察 10101 中间的 1 如何被两次匹配共用。', t('GUI.md#built-in-viewer','GUI.zh-CN.md#内置查看器'))}
{feature('editor','Edit a custom project','编辑自定义工程','Create or import a local lab. Edit the comparator, run its testbench and trace a failed assertion back to the source.','新建或导入本地实验，修改比较器，运行自检并定位出错代码。','CUSTOM.md')}</div></section>
<section class="wrap" id="teach"><div class="kicker">{t('Teaching resources','教学资源')}</div><h2>{t('Choose a learning path','选择学习路线')}</h2><div class="paths">
{resource('Students','大学生','Predict the truth table, simulate and explain any differences.','先预测真值表，再仿真并解释差异。','TEACHING.md')}
{resource('Instructors','教师','Plan a 45–90 minute class around measured waveforms.','围绕实测波形设计 45–90 分钟课堂。','TEACHING.md#teaching-plan--课堂安排')}
{resource('FPGA beginners','FPGA 初学者','Debug a four-bit comparator in simulation before working with hardware.','先在仿真中调试四位比较器，再考虑上板。','CUSTOM.md')}</div></section>
</main>
<footer><div class="wrap pair">
<div id="versions"><h2>{t('Releases','版本记录')}</h2>
{''.join(button('v'+v, RELEASE+v) for v in ('0.3.0','0.2.0','0.1.0'))}
<p>{t('Windows and Ubuntu tested. macOS remains unverified.','已验证 Windows 和 Ubuntu，macOS 尚未验证。')}</p></div>
<div id="community"><h2>{t('Community','社区贡献')}</h2>
{button(t('Feedback','使用反馈'),DOC+'FEEDBACK.md')}{button('Issues',REPO+'/issues')}
{button(t('Contribute','贡献指南'),REPO+'/blob/main/CONTRIBUTING.md')}{button('MIT',REPO+'/blob/main/LICENSE')}
<p>HDL LabKit · {t('Local simulation, no tracking.','本地仿真，本站不接入追踪服务。')}</p></div></div></footer>
</body></html>
"""


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "zh").mkdir(exist_ok=True)
    for slug, *_ in LABS:
        lab = ROOT / "examples" / slug
        copyfile(lab / "circuit.svg", OUT / f"{slug}-circuit.svg")
        wave = ROOT / "docs/media/fsm.svg" if slug == "fsm" else lab / "waveform.svg"
        copyfile(wave, OUT / f"{slug}-wave.svg")
    for name in ("waves.png", "editor.png"):
        copyfile(ROOT / "docs/gui" / name, OUT / name)
    for name in ("mark.svg", "style.css", "app.js"):
        copyfile(SITE / name, OUT / name)
    for zh in (False, True):
        (OUT / ("zh/index.html" if zh else "index.html")).write_text(render(zh), encoding="utf-8")
    (OUT / "sitemap.xml").write_text(
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f'<url><loc>{BASE}</loc></url><url><loc>{BASE}zh/</loc></url></urlset>', encoding="utf-8")


if __name__ == "__main__":
    build()
