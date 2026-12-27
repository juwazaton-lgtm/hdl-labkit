# HDL LabKit

[![CI](https://github.com/juwazaton-lgtm/hdl-labkit/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/juwazaton-lgtm/hdl-labkit/actions/workflows/ci.yml?query=branch%3Amain)
[![v0.1.0](https://img.shields.io/github/v/release/juwazaton-lgtm/hdl-labkit)](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.1.0)
[![MIT](https://img.shields.io/badge/license-MIT-147d72)](LICENSE)

[中文](docs/README.zh-CN.md) · [Teaching guide / 教学指南](docs/TEACHING.md) · [CLI reference](docs/GUIDE.md)

**What happens when a counter rolls over, or two bit patterns overlap?**
Run a small Verilog circuit on your computer, check the testbench verdict,
then inspect the exact cycle in a waveform. HDL LabKit uses Icarus Verilog
and provides terminal output, JSON v1 and optional VCD export.

![Three CLI runs with LABKIT_PASS and selected JSON fields](docs/media/terminal.svg)

## Quick start

1. [Set up Python 3.10+, a virtual environment and Icarus](docs/GUIDE.md#platform-setup)
   on Windows, Ubuntu or macOS. Both `iverilog` and `vvp` must be on PATH.
2. Download the wheel, the **.tar.gz** distribution and `SHA256SUMS.txt` from
   [v0.1.0](https://github.com/juwazaton-lgtm/hdl-labkit/releases/tag/v0.1.0) into one directory.
   [Verify both hashes](docs/GUIDE.md#quick-start). The wheel installs the CLI.
   The source distribution contains the labs.
3. In that directory, with the environment active, run

```sh
python -m pip install --no-index --no-deps ./hdl_labkit-0.1.0-py3-none-any.whl
tar -xf hdl_labkit-0.1.0.tar.gz
cd hdl_labkit-0.1.0
hdl-labkit doctor
hdl-labkit run examples/half_adder/lab.json
```

Expect two tool paths and `LABKIT_PASS`. From a trusted checkout, install with
`python -m pip install .` and run the last two commands from the root.

## Read the circuit

| Lab | Question |
| --- | --- |
| [Half-adder](examples/half_adder/) | When are sum and carry different? |
| [Two-bit counter](examples/counter/README.md) | What follows 11 on the next rising edge? |
| [101 detector](examples/fsm/README.md) | Can the last 1 start another match? |

```sh
hdl-labkit run examples/counter/lab.json --json
hdl-labkit run examples/fsm/lab.json --json --vcd detector.vcd
gtkwave detector.vcd
```

![FSM waveform with detected high at 35–45, 55–65 and 165–175 ns](docs/media/fsm.svg)

The first two pulses share the middle 1 in 10101. The terminal graphic
shows the pass marker and selected JSON fields. The plot uses all four
signals shown over the full VCD interval. [Reproduce both](docs/TEACHING.md#reproduce).

Use trusted local HDL only. Timeouts provide no isolation. VCD export requires
a new filename and hard links. GTKWave is an optional external viewer.
Exit codes are 0 for pass, 1 for compilation or simulation failure and 2 for
setup, timeout or export errors.

CI tests Python 3.10 and 3.14 on Windows x64, Ubuntu x64 and macOS arm64.
[Report a bug or propose a feature](https://github.com/juwazaton-lgtm/hdl-labkit/issues/new/choose) ·
[Share feedback](docs/FEEDBACK.md) · [Contribute](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)
