---
name: run-lab-check
description: "Use for real Icarus simulation or CLI regression checks on trusted local HDL LabKit manifests. Skip for static reviews, GUI-only checks or untrusted sources."
---

# Run Lab Check

1. From the repo root, inspect the requested lab.json, its relative sources and any includes. Confirm trust before execution. For all labs, enumerate examples/*/lab.json and run each separately.
2. Run `hdl-labkit doctor` and record Python, iverilog and vvp versions. For source validation use `python -m hdl_labkit.cli` with src on PYTHONPATH in place of the installed command. If tools are missing, mark simulation unverified.
3. For each manifest run `hdl-labkit run MANIFEST`, then `hdl-labkit run MANIFEST --json --vcd NEW_PATH`. Substitute quoted path arguments and use a fresh file in a temporary directory on a volume supporting hard links. Keep the default timeout unless specified.
4. Check both process codes, a standalone LABKIT_PASS line, parsed schema_version 1, status pass, exit_code 0 and the returned vcd path. Read the trace timescale, variable definitions, dumpvars and a transition against a predicted testbench event. Report a missing trace separately.
5. For expected negatives compare the actual phase and exit code with the fixture (1 fail, 2 error). Never alter fixtures to obtain a pass. Report each lab, commands, results, VCD bytes and timing evidence or redacted diagnostics.
