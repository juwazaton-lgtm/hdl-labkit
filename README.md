# HDL LabKit

Run a Verilog lab on your computer and find out whether the circuit passed.
HDL LabKit compiles the design and its self-checking testbench with Icarus
Verilog. You can read the result in a terminal, use JSON in a script or
inspect a VCD waveform in an external viewer.

**v0.1.0** · [中文快速入门](docs/README.zh-CN.md) · [Installation and CLI guide](docs/GUIDE.md) · [MIT license](LICENSE)

## Quick start

Use Python 3.10+ and install Icarus Verilog separately. Both `iverilog` and
`vvp` must be on PATH. [Set up a virtual environment](docs/GUIDE.md#platform-setup)
on Windows, Ubuntu or macOS.

**Have a private candidate ZIP?** Unzip it first. For a release, use the wheel,
source archive and `SHA256SUMS.txt` from one build. [Verify the files](docs/GUIDE.md#quick-start)
before installing. The wheel provides the CLI. The source archive contains
the labs.

```sh
python -m pip install --no-index --no-deps ./hdl_labkit-0.1.0-py3-none-any.whl
tar -xf hdl_labkit-0.1.0.tar.gz
cd hdl_labkit-0.1.0
hdl-labkit doctor
hdl-labkit run examples/half_adder/lab.json
```

From a trusted checkout instead, run `python -m pip install .` at the root,
then run the last two commands there. Expect two tool paths and
`LABKIT_PASS`. Exit codes are 0 for a pass, 1 for a compile or simulation
failure and 2 for a setup, timeout or export error.

| Lab | What to check | Try it from the source root |
| --- | --- | --- |
| [Half-adder](examples/half_adder/) | Sum and carry for all four input pairs | `hdl-labkit run examples/half_adder/lab.json` |
| [Counter](examples/counter/README.md) | Synchronous reset and rollover from 3 to 0 | `hdl-labkit run examples/counter/lab.json --json` |
| [101 detector](examples/fsm/README.md) | Two overlapping matches in 10101 | `hdl-labkit run examples/fsm/lab.json --vcd detector.vcd` |

Run only trusted local HDL. Temporary files and timeouts provide no isolation.
Export requires a new filename on a filesystem that supports hard links.
There is no built-in waveform viewer. Try `gtkwave detector.vcd` if GTKWave is installed.

CI exercises Python 3.10 and 3.14 on Windows x64, Ubuntu x64 and macOS arm64.
See [tested versions and troubleshooting](docs/GUIDE.md#verification-scope),
[bug reports](CONTRIBUTING.md), [voluntary feedback](docs/FEEDBACK.md) and
[changes](CHANGELOG.md).
