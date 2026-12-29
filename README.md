# HDL LabKit

[![CI](https://github.com/juwazaton-lgtm/hdl-labkit/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/juwazaton-lgtm/hdl-labkit/actions/workflows/ci.yml?query=branch%3Amain)
[![Latest release](https://img.shields.io/github/v/release/juwazaton-lgtm/hdl-labkit)](https://github.com/juwazaton-lgtm/hdl-labkit/releases/latest)
[![MIT](https://img.shields.io/badge/license-MIT-147d72)](LICENSE)

[中文](docs/README.zh-CN.md) · [Teaching guide / 教学指南](docs/TEACHING.md) · [CLI reference](docs/GUIDE.md)

**Build, simulate and debug Verilog circuits on your own computer.** Start with eight original, self-checking labs or create a project in the bilingual Verilog editor. Run Icarus Verilog, open the built-in VCD viewer and measure the time between two edges with dual cursors. No FPGA board or cloud account required.

**[Download v0.3.0](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.3.0)** · [Quick start](#quick-start) · [Upgrade](docs/TRIAL.md) · [Release notes](docs/RELEASE-0.3.0.md)

![Built-in viewer showing the 101 detector with cursors at 35 ns and 55 ns](docs/gui/waves.png)

**Why do two matches fit in five bits?** In `10101`, the middle 1 belongs to both matches. The captured simulation shows two rising edges of `tb.detected` separated by **20 ns**. [Measure it yourself](docs/GUI.md#built-in-viewer) · [Watch the 15-second GTKWave demo](docs/TEACHING.md#demo)

| Start here | Try this |
| --- | --- |
| Students | [Run the half-adder](#quick-start) and check all four input pairs against the truth table. |
| Teachers | [Plan a 45–90 minute class](docs/TEACHING.md) using circuit diagrams, measured traces and exercises. |
| FPGA beginners | [Trace the counter](examples/counter/README.md), then [edit a comparator](docs/CUSTOM.md) and reproduce a failing assertion before trying hardware. |

Windows and Ubuntu passed release CI on Python 3.10 and 3.14. **macOS remains unverified.** Run only trusted HDL. Timeouts do not sandbox simulations.

## Quick start

### Prepare once

Save these three [v0.3.0 release files](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.3.0) in an empty folder.

[Wheel](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.3.0/hdl_labkit-0.3.0-py3-none-any.whl) · [Labs and lessons (.tar.gz)](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.3.0/hdl_labkit-0.3.0.tar.gz) · [SHA256SUMS.txt](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.3.0/SHA256SUMS.txt)

[Verify both hashes](docs/GUIDE.md#quick-start). Follow the [Windows](docs/GUIDE.md#windows-powershell) or [Ubuntu](docs/GUIDE.md#ubuntu) steps for Python 3.10+, a virtual environment and Icarus. Tk is optional for CLI users.

### Five minutes to a first waveform

**1. Install and run.** In the same terminal, install the CLI and GUI from the wheel.
Extract the archive for the examples.

```sh
python -m pip install --no-index --no-deps ./hdl_labkit-0.3.0-py3-none-any.whl
python -m pip show hdl-labkit
tar -xf hdl_labkit-0.3.0.tar.gz
cd hdl_labkit-0.3.0
hdl-labkit doctor
hdl-labkit run examples/half_adder/lab.json
```

Check for version `0.3.0` and paths to both `iverilog` and `vvp`.
A line reading **`LABKIT_PASS`** means the half-adder passed all four input pairs.

**2. Inspect the result.** From the unpacked folder, choose a fresh filename on a local filesystem that supports hard links.

```sh
hdl-labkit run examples/half_adder/lab.json --json --vcd half-adder.vcd
```

Look for `"status": "pass"`, `"exit_code": 0` and a `vcd` path.
Without Tk, open the exported file later in a VCD reader such as GTKWave.

**3. Read the waveform.** Launch `hdl-labkit-gui`, click **Open VCD…** and select `half-adder.vcd`.
Find `tb.a`, `tb.b`, `tb.sum` and `tb.carry`. At 3 ns both inputs are high, the sum falls to 0 and carry rises to 1. [Compare the truth table](examples/half_adder/README.md).

**4. Make a change.** Choose **New** and template **1** for a [four-bit comparator](docs/CUSTOM.md). Edit the comparison, save and return to the simulator. Review the files before confirming trust. Run the testbench, check the JSON report and follow the failure back to the code. Use **Import** to edit a copy of an existing project.

![Verilog editor with the comparator testbench and line numbers](docs/gui/editor.png)

## Eight original labs

| Lab | Folder under `examples/` | Predict before running |
| --- | --- | --- |
| [Half-adder](examples/half_adder/README.md) | `half_adder` | Why does 1 + 1 set carry? |
| [Full adder](examples/full_adder/README.md) | `full_adder` | How does carry-in change the sum? |
| [4-to-1 multiplexer](examples/mux4/README.md) | `mux4` | Which input reaches the output? |
| [Two-bit counter](examples/counter/README.md) | `counter` | What follows binary 11? |
| [Shift register](examples/shift_register/README.md) | `shift_register` | What happens when enable is low? |
| [Clock divider](examples/clock_divider/README.md) | `clock_divider` | What changes with an odd divisor? |
| [PWM generator](examples/pwm/README.md) | `pwm` | When does a new duty setting take effect? |
| [101 detector](examples/fsm/README.md) | `fsm` | Can two matches share one bit? |

Try the [lab catalog](examples/README.md) in order. For a timing challenge, run
`hdl-labkit run examples/fsm/lab.json --json --vcd detector.vcd`.
The first two matches of `101` in `10101` share one input bit.

![FSM detected pulses at 35–45, 55–65 and 165–175 ns](docs/media/fsm.svg)

![CLI results from the half-adder, counter and sequence detector](docs/media/terminal.svg)

[Reproduce the figures](docs/TEACHING.md#reproduce) · [CLI and exit codes](docs/GUIDE.md#build-a-lab) · [Changelog](CHANGELOG.md)

## Get help or contribute

[Bug report](https://github.com/juwazaton-lgtm/hdl-labkit/issues/new?template=bug.yml) · [Feature request](https://github.com/juwazaton-lgtm/hdl-labkit/issues/new?template=feature.yml) · [Usage feedback](https://github.com/juwazaton-lgtm/hdl-labkit/issues/new?template=first-run.yml)

A short description in English or Chinese is enough to start. Omit personal paths, secrets and private coursework.
See the [first contribution guide](CONTRIBUTING.md).
