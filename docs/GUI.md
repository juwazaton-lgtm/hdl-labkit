# HDL LabKit desktop

[中文说明](GUI.zh-CN.md) · [CLI and environment setup](GUIDE.md)

Use this optional Tkinter window to run trusted Verilog labs locally. The
desktop invokes the same Python interpreter's `hdl_labkit run --json` command.
It runs the CLI in a worker thread, without a shell. The CLI still works on
machines without Tk or a display.

![English light theme showing a successful PWM run and the Icarus log](gui/light.png)

## Install this checkout

Use a checkout containing `src/hdl_labkit/gui.py`. The published v0.1.0 wheel
predates the desktop available in the v0.2.0 candidate. From the
repository root, [prepare a fresh virtual environment and install Icarus](GUIDE.md#platform-setup).
Use Python 3.10+ and a graphical desktop. Verify Tk first.

```sh
python -m tkinter
```

Close the test window. On Windows enable Tcl/Tk in the Python installer if
needed. For Ubuntu's system Python install `python3-tk`. With Homebrew install
the matching Tk package, for example `python-tk@3.14` for Python 3.14.
Install the local checkout into the active environment.

```sh
python -m pip install .
python -m hdl_labkit.gui
```

The `hdl-labkit-gui` command opens the same window. Keep the trusted lab
directory available separately. The wheel installs the app, not the examples.

## Run a lab

1. **Check** shows the active Python version and whether the executable
   files for `iverilog`, `vvp` and optionally `gtkwave` can be found on PATH.
   Restart after changing the system PATH. Use `hdl-labkit doctor` in the same
   environment for the Icarus paths.
2. Starting in the root scans `./examples`. **Choose folder** scans recursively
   for files named `lab.json`. **Rescan** after adding a lab. Hidden dot entries,
   symbolic links, Windows junctions and unreadable subfolders are skipped.
   **Open lab.json** (Ctrl+O) selects a single manifest. Scanning does not run HDL.
3. Expect [eight labs](../examples/README.md). The screenshot shows PWM. Choose `fsm`. Read the manifest, HDL and testbench first. Only confirm trust
   for your own or reviewed local sources. A timeout and temporary directory
   provide no sandbox. Changing labs or rescanning clears the confirmation.
4. Optionally select **Export VCD** and choose a new file such as `detector.vcd`.
   The manifest must declare a VCD and the bench must dump it. Use an existing
   local directory with hard links, without link components or `..`.
5. Set **Timeout per stage** (1–300 seconds, default 15). Click **Run simulation**
   or press Ctrl+Enter. Compilation and simulation each have their own limit.
   Theme and language controls remain available. Wait for the current operation
   to finish before closing.
6. Read **Simulation log** or **JSON report**. The report preserves JSON v1 fields.
   The language switch changes the interface and leaves technical output intact.

| Result | Meaning | What to check |
| --- | --- | --- |
| PASS · 0 | The simulation exited successfully with LABKIT_PASS | Inspect the output or open the trace |
| FAIL · 1 | Compile or simulation failure | Check the stage, compiler output and testbench assertions |
| ERROR · 2 | CLI setup, manifest, timeout or export problem | Check tools, paths, timeout and permissions |

Window validation and launch errors also show ERROR. There is no JSON tab
content until the CLI returns a valid report. Logs and reports can contain
absolute paths. Redact these and any personal or course information before sharing.

## View a waveform

**Open in GTKWave** uses the last successful export for this selection.
If GTKWave is absent, you can still run, export and inspect the file later.
In GTKWave expand `tb`, add `clk`, `reset`, `bit_in` and `detected`, then zoom
to fit. For the FSM, expect pulses at 35–45, 55–65 and 165–175 ns.

Each successful export clears the pending filename. Select a fresh name to
export again. The app refuses to overwrite a file or reopen a trace whose
file identity, size or modification time has changed. This check cannot
isolate a malicious local process. A failed run clears the viewer action.

## Verify

Run `python -m unittest discover -s tests -v` for the headless tests. To exercise
actual Tk controls and simulation, run `python scripts/check_gui.py` on a
desktop or `xvfb-run -a python scripts/check_gui.py` on Linux with Xvfb and xauth.

Both guide screenshots are application window captures from Windows with
Python 3.14, Tk 9 and Icarus 13.0. Paths and elapsed times depend on the machine.
