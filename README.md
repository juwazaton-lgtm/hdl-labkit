# HDL LabKit

[![CI](https://github.com/juwazaton-lgtm/hdl-labkit/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/juwazaton-lgtm/hdl-labkit/actions/workflows/ci.yml?query=branch%3Amain)
[![Latest release](https://img.shields.io/github/v/release/juwazaton-lgtm/hdl-labkit)](https://github.com/juwazaton-lgtm/hdl-labkit/releases/latest)
[![MIT](https://img.shields.io/badge/license-MIT-147d72)](LICENSE)

[中文](docs/README.zh-CN.md) · [Teaching guide / 教学指南](docs/TEACHING.md) · [CLI reference](docs/GUIDE.md)

**Run your first Verilog circuit on your own computer.** HDL LabKit pairs eight original
digital circuits with self-checking testbenches. It uses Icarus Verilog to simulate
each design and shows exactly when the output changes.

Students can check a truth table before trying an FPGA board. Instructors can use
the [lessons](docs/TEACHING.md) in class or collect JSON v1 results from trusted labs.
Choose the terminal or the bilingual Tk desktop. No board, cloud account or API key is required.

**[Download v0.2.0](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.2.0)** · [Release notes](docs/RELEASE-0.2.0.md) · [Troubleshooting](docs/GUIDE.md#troubleshooting)

Windows and Ubuntu passed CI with Python 3.10 and 3.14. **macOS is unverified for v0.2.0.**
Run only trusted HDL. A timeout does not isolate a simulation.

**[Watch the 15-second FSM demo](docs/TEACHING.md#demo)** · [Eight illustrated lessons](examples/README.md)

**Development preview · [Built-in VCD viewer](docs/GUI.md#built-in-viewer)**
Install this checkout with `python -m pip install .` in a fresh environment with Tk.
Launch `hdl-labkit-gui` and choose **Open VCD…** or **View trace** after export.
Measure two edges, compare buses and inspect X/Z locally without GTKWave.
The published v0.2.0 wheel predates this feature. macOS remains unverified.

**[Create your own four-bit comparator](docs/CUSTOM.md)** in the development
desktop. Start from a combinational, sequential or blank template. Edit Verilog
and tests, reproduce a failure, then inspect the repaired circuit's waveform.
Use **Import** to work on a copy of a local project.

## Quick start

### Prepare once

Save the [wheel](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.2.0/hdl_labkit-0.2.0-py3-none-any.whl),
[lab archive](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.2.0/hdl_labkit-0.2.0.tar.gz)
and [SHA256SUMS.txt](https://github.com/juwazaton-lgtm/hdl-labkit/releases/download/v0.2.0/SHA256SUMS.txt) in one empty folder.
[Check both SHA-256 hashes](docs/GUIDE.md#quick-start) before installing.
Follow the [Windows](docs/GUIDE.md#windows-powershell) or [Ubuntu](docs/GUIDE.md#ubuntu)
steps to prepare Python 3.10+, a virtual environment and Icarus in that folder.

### Five minutes to a first waveform

**1. Install and run.** In the same terminal, install the CLI and GUI from the wheel.
Extract the archive for the examples.

```sh
python -m pip install --no-index --no-deps ./hdl_labkit-0.2.0-py3-none-any.whl
python -m pip show hdl-labkit
tar -xf hdl_labkit-0.2.0.tar.gz
cd hdl_labkit-0.2.0
hdl-labkit doctor
hdl-labkit run examples/half_adder/lab.json
```

Check for version `0.2.0` and paths to both `iverilog` and `vvp`.
A line reading **`LABKIT_PASS`** means the half-adder passed all four input pairs.

**2. Inspect the result.** From the unpacked folder, choose a fresh filename on a local filesystem that supports hard links.

```sh
hdl-labkit run examples/half_adder/lab.json --json --vcd half-adder.vcd
```

Look for `"status": "pass"`, `"exit_code": 0` and a `vcd` path.
With optional GTKWave, run `gtkwave half-adder.vcd`, expand `tb` and add
`a`, `b`, `sum` and `carry`. At 3 ns both inputs are high. The sum falls to zero and carry rises to one.
[Check the truth table](docs/TEACHING.md).

**3. Try the desktop.** With Tk and a graphical display, run

```sh
python -m hdl_labkit.gui
```

The [GUI](docs/GUI.md) scans `examples/`. Choose `half_adder`, review its files, confirm trust
and click **Run simulation**. Expect **PASS**. Without Tk you can continue using the CLI.

![The desktop shows eight labs and a passing PWM simulation](docs/gui/light.png)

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
