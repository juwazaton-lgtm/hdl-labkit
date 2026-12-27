# HDL LabKit v0.1.0

> Draft for owner review. Confirm the tagged commit and its matching
> build before publication. Insert the wheel and sdist SHA-256 values from that
> build here and remove this notice. No release has been published.

## Run a Verilog lab locally

HDL LabKit runs a trusted Verilog design and its self-checking testbench
with Icarus Verilog. Try the half-adder, watch a two-bit counter roll over,
or detect two overlapping matches in 10101. The CLI can print a result,
emit JSON v1 for a script or export a VCD trace for an external viewer.

## Install from this release

Use Python 3.10+ in a fresh virtual environment. Install Icarus separately
and put both `iverilog` and `vvp` on PATH. Download the wheel, the
`hdl_labkit-0.1.0.tar.gz` source distribution and `SHA256SUMS.txt` together.
Verify both digests following the [installation guide](https://github.com/juwazaton-lgtm/hdl-labkit/blob/main/docs/GUIDE.md#quick-start).
The CLI comes from the wheel. The labs come from the source distribution.

```sh
python -m pip install --no-index --no-deps ./hdl_labkit-0.1.0-py3-none-any.whl
tar -xf hdl_labkit-0.1.0.tar.gz
cd hdl_labkit-0.1.0
hdl-labkit doctor
hdl-labkit run examples/half_adder/lab.json
hdl-labkit run examples/counter/lab.json --json
hdl-labkit run examples/fsm/lab.json --vcd detector.vcd
```

Look for `LABKIT_PASS` or JSON status `pass`. A failed compilation or
simulation returns 1. Setup, timeout and export errors return 2.

## Compatibility and limits

The test matrix covers Python 3.10 and 3.14 on Ubuntu x64, Windows x64
and macOS arm64. Other combinations may be untested. Use trusted local
HDL only. There is no sandbox or built-in viewer. VCD export needs a new
filename on a local filesystem with hard links. GTKWave is optional.

[English quick start](https://github.com/juwazaton-lgtm/hdl-labkit#quick-start) ·
[中文指南](https://github.com/juwazaton-lgtm/hdl-labkit/blob/main/docs/README.zh-CN.md) ·
[Report a reproducible bug](https://github.com/juwazaton-lgtm/hdl-labkit/issues) ·
[MIT license](https://github.com/juwazaton-lgtm/hdl-labkit/blob/main/LICENSE)

Redact names, credentials, paths and private coursework from all reports.
