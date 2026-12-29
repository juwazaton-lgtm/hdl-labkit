# Installation and CLI guide

[HDL LabKit v0.2.0](../README.md) · [中文快速入门](README.zh-CN.md)

## Quick start

Use Python 3.10+ and Icarus Verilog (`iverilog` and `vvp` on PATH).
For the complete walkthrough see [Five minutes to a first waveform](../README.md#five-minutes-to-a-first-waveform).
You do not need Git, a build tool or an account on a package index.

1. Save the three [v0.2.0 release assets](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.2.0) in one empty folder.
   Choose `hdl_labkit-0.2.0-py3-none-any.whl`, `hdl_labkit-0.2.0.tar.gz` and `SHA256SUMS.txt`.
   GitHub's automatic source snapshots have different hashes.
   Compare both files with the checksum list and [release notes](RELEASE-0.2.0.md).
   Stop if either differs. In the download folder, use the command for your system.

   | System | Command | Expected result |
   | --- | --- | --- |
   | Windows PowerShell | `Get-FileHash *.whl,*.tar.gz \| Format-List Hash,Path` | Match both hashes to the corresponding lines in `SHA256SUMS.txt`, ignoring letter case. |
   | Ubuntu | `sha256sum -c SHA256SUMS.txt` | Both files report `OK`. |
   | macOS (unverified) | `shasum -a 256 -c SHA256SUMS.txt` | Both files report `OK`. |

2. Follow the [platform steps](#platform-setup) in that folder. Keep the virtual environment active.
   Install the wheel for the CLI. Unpack the source archive for the eight
   labs under `hdl_labkit-0.2.0/examples/`. The wheel alone has no lab files.

```sh
python -m pip install --no-index --no-deps ./hdl_labkit-0.2.0-py3-none-any.whl
python -m pip show hdl-labkit
hdl-labkit doctor
tar -xf hdl_labkit-0.2.0.tar.gz
cd hdl_labkit-0.2.0
hdl-labkit run examples/half_adder/lab.json
```

Expect version `0.2.0`, both tool paths and a line containing `LABKIT_PASS`.
Stay in this directory to try a JSON report and export a waveform to a new file.

```sh
hdl-labkit run examples/counter/lab.json --json
hdl-labkit run examples/fsm/lab.json --json --vcd first-run.vcd
```

Both reports should show `"status": "pass"` and `"exit_code": 0`.
The detector report should also name `first-run.vcd`. Open it with
`gtkwave first-run.vcd` if installed. See the [counter](../examples/counter/README.md)
and [101 detector](../examples/fsm/README.md) walkthroughs.
Please [share a redacted experience](FEEDBACK.md), even if setup failed.

## Platform setup

Use a new virtual environment in the folder containing the downloaded files.
Prefer Python 3.14 for a new installation. Run the commands for your system,
check `python --version` (3.10+) in the active environment, then return to step 2 of [Quick start](#quick-start).

### Windows (PowerShell)

Install 64-bit Python and [MSYS2](https://www.msys2.org/). In the MSYS2
UCRT64 terminal install [Icarus](https://packages.msys2.org/packages/mingw-w64-ucrt-x86_64-iverilog):

```sh
pacman -S --needed mingw-w64-ucrt-x86_64-iverilog
```

In PowerShell in the downloaded folder, adjust the MSYS2 path if necessary.
These PATH changes apply only to this session. Replace `-3.14` with your installed Python version (3.10 or newer).

```powershell
py -3.14 -m venv .venv
$env:Path = "$PWD\.venv\Scripts;C:\msys64\ucrt64\bin;$env:Path"
```

### Ubuntu

For the optional desktop, include `python3-tk` in the install command. The CLI works without it.

```sh
sudo apt-get update
sudo apt-get install -y python3 python3-venv iverilog
python3 --version
python3 -m venv .venv
. .venv/bin/activate
```

### macOS (Apple silicon)

**macOS is unverified for v0.2.0.** These instructions are provisional. Use [Homebrew](https://formulae.brew.sh/formula/icarus-verilog) from a native terminal.

```sh
brew install python@3.14 icarus-verilog
python3.14 -m venv .venv
. .venv/bin/activate
```

### Verification scope

| Environment | Python | Icarus Verilog |
| --- | --- | --- |
| Ubuntu 26.04 x86-64 | 3.10, 3.14 | 12.0 |
| macOS arm64 (experimental) | 3.10, 3.14 | v0.2.0 unverified |
| Windows Server 2025 x64 | 3.10, 3.14 | 13.0 UCRT64 |
| Windows 11 x64 | 3.13 | 13.0 MINGW64 |

Check the CI run for the exact revision and any test skips. Other OS versions
and architectures are unverified. To build from source or repeat the checks,
follow the [release checklist](RELEASE.md).

### Optional desktop

After the quick start, run `python -m hdl_labkit.gui` from the unpacked
source directory with Tkinter and a graphical display. See the [desktop guide](GUI.md). The v0.1.0 release predates this feature.

### Troubleshooting

| Symptom | What to try |
| --- | --- |
| Python is missing or too old | On Windows check `py --list`. On Ubuntu check `python3 --version` and install `python3-venv` if environment creation fails. Recreate the environment with Python 3.10+ in a fresh folder. |
| The install succeeded but the command is missing | Run `python -m pip show hdl-labkit` in the active environment. Try `python -m hdl_labkit doctor`. On Ubuntu use `command -v iverilog vvp` to check PATH. |
| The GUI is empty | Start inside `hdl_labkit-0.2.0` or use **Choose folder** and point to the unpacked `examples` directory. |
| Tk fails to open | Test `python -m tkinter` on a graphical desktop. Enable Tcl/Tk in the Windows Python installer or install `python3-tk` for Ubuntu system Python. Use the CLI over a headless connection. |
| GTKWave is missing or blank | VCD export works without a viewer. Install GTKWave separately, put `gtkwave` on PATH and restart the GUI. Open the file, expand `tb`, add signals and zoom to fit. |
| The lab fails | Read the first compiler or testbench error. Use `--json` to distinguish a failing circuit (exit 1) from setup or export errors (exit 2). |


- If `doctor` exits with 2, check `iverilog -V` and `vvp -V` in the same shell.
  On Windows, use `Get-Command python, hdl-labkit, iverilog, vvp` to spot mixed
  installations. Keep the simulator DLLs beside the executables.
- If compilation fails after adding GTKWave on Windows, try putting the Icarus
  tool directory before the GTKWave directory in this session's PATH. Restart
  the GUI from that terminal and retry. Some Windows bundles conflict even
  when `doctor` finds both executables.
- If `hdl-labkit` is missing, re-enter the virtual environment. For a missing
  manifest, run from the source root or use an absolute manifest path.
- Export to a new file on a local hard-link-capable filesystem. Avoid linked
  folders and Windows reparse points. Standard macOS `/tmp` and `/var`
  aliases are recognized. Do not resolve user links to bypass validation.
- A missing simulator invalidates platform verification. On Windows, only the
  symlink test may skip if the account lacks permission to create links.
  The directory junction test still runs.

## Build a lab

A `lab.json` identifies the top-level testbench and relative source file paths. A trusted testbench must emit a line containing exactly `LABKIT_PASS` on success and call `$fatal` on failure.

A pass requires both a zero simulator exit code and the exact marker on stdout.
If the simulator exits with an error, the runner suppresses standalone success markers and keeps diagnostics.

| Exit code | Meaning |
| --- | --- |
| 0 | Passed |
| 1 | Compilation failed, simulation failed, or success marker missing |
| 2 | Setup, manifest, execution or export error, or timeout |

Use `hdl-labkit run examples/half_adder/lab.json --timeout 5` to allow five seconds each for compilation and simulation. The default is 15 seconds per stage. Valid values are 1–300.

After installation, run `python -m unittest discover -s tests -v`. Real Icarus tests skip if either executable is missing.

**Security** — Run trusted local source code and testbenches only. The temporary directory and timeout provide no isolation. Do not execute untrusted submissions. A future hosted runner requires independent isolation and resource controls.

## Export a VCD waveform

The [eight-lab catalog](../examples/README.md) includes five lessons added after v0.1.0.
Use the v0.2.0 source distribution for all eight. Only three shipped in v0.1.0.
All eight examples support `--vcd FILE`. Without it, they skip dumping.
Choose a new destination in an existing directory. Relative destinations
start at the directory where you run the command. GTKWave is optional.

```sh
hdl-labkit run examples/fsm/lab.json --vcd detector.vcd
gtkwave detector.vcd
```

For your own lab, set `"vcd": "traces/signals.vcd"` in `lab.json`.
This path is relative to the private simulation directory. Use forward
slashes, no absolute paths, empty components, `.`, `..` or reserved names.
The runner creates subdirectories there and passes `+labkit_vcd` to vvp.
Use the same path in your testbench. The runner never searches for dumps.

```verilog
initial begin
    if ($test$plusargs("labkit_vcd")) begin
        $dumpfile("traces/signals.vcd");
        $dumpvars(0, tb);
    end
end
```

Only passing simulations can export. The runner checks for a regular,
single-link file with a VCD variable declaration, end of definitions and
following data. This is a header check, not a complete VCD parser.
Choose a local destination without `..` or symlinks. Existing files and
links are never replaced. The runner stages a copy and publishes it with
a hard link, so the destination filesystem must support hard links.
Use a trusted directory. Failed simulations and timeouts discard their
temporary files. A missing dump or failed export returns 2.

## JSON results (schema version 1)

Add `--json` to `run` to write one JSON object on one line to stdout.
Without this flag, the CLI keeps its text output.

```sh
hdl-labkit run examples/counter/lab.json --json
```

Some Icarus versions also include a finish location in this example result.

```json
{"schema_version":1,"status":"pass","exit_code":0,"phase":"simulate","message":"","stdout":"LABKIT_PASS\n","stderr":""}
```

| Required field | Type | Meaning |
| --- | --- | --- |
| `schema_version` | integer | `1` for this contract |
| `status` | string | `pass` (0), `fail` (1), or `error` (2) |
| `exit_code` | integer | Same as the CLI process exit code |
| `phase` | string | `manifest` validates inputs, `setup` finds tools, `compile` runs iverilog, `simulate` runs vvp, and `export` identifies an export error. |
| `message` | string | Runner diagnostic, empty on success |
| `stdout`, `stderr` | strings | Corresponding tool streams from completed stages, in order. Empty if unavailable. |

With `--json --vcd detector.vcd`, a successful result keeps `phase: "simulate"`
and adds the string field `"vcd": "detector.vcd"` for the destination.
The key is absent on errors and when export is off. Missing or invalid
declarations return phase `manifest`. Destination and artifact errors
return phase `export`, status `error` and exit code 2.

Use `status` and `exit_code` for decisions. Only simulator stdout counts toward a pass.
Tool output is escaped inside the object, including quotes and line breaks.
Undecodable bytes are replaced. On timeout, `phase` identifies the interrupted
stage and `message` gives its limit. CLI usage errors from argument parsing
and `doctor` retain their text format.
