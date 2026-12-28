---
name: scaffold-lab
description: "Use to scaffold a new original teaching lab under examples. Skip for existing lab edits, simulation-only requests or tasks forbidding new HDL files."
---

# Scaffold Lab

1. Agree on the learning goal, interface, timing and unique snake_case name. Refuse to overwrite an existing directory. Compare examples/full_adder and examples/counter for structure.
2. Create examples/NAME/ with NAME.v, tb.v, README.md and lab.json. Use relative source names, for example `{"top":"tb","sources":["NAME.v","tb.v"],"vcd":"NAME.vcd"}` after substitution. Keep the DUT synthesizable. Delegate self-checks to $edit-testbench when implementation is requested. Label incomplete scaffolds and never insert unconditional success.
3. Explain the circuit, predicted edge or truth table, boundary cases, exercise and answer in English and Chinese. Link from examples/README.md. Only illustrate measured VCD results. Review scripts/render_waveforms.py before regenerating any tracked figures.
4. Check MANIFEST.in, scripts/check_candidate.py source allowlist, scripts/check_wheel.py lab lists, scripts/check_gui.py expected set and tests/test_teaching.py fixtures. Update affected entries within scope and list outstanding registration work. Keep GUI discovery generic.
5. Report created files, outstanding implementation and verification. Use $run-lab-check for a runnable lab and check packaging when registration changes.
