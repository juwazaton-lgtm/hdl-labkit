---
name: edit-testbench
description: "Use when explicitly asked to write or revise a Verilog testbench, including regression cases. Skip for verification-only requests, RTL-only edits or when test changes are prohibited."
---

# Edit Testbench

1. Read the lab specification, manifest, DUT ports and current tb.v. Define expected outputs independently from the RTL. Preserve existing checks and keep the DUT unchanged.
2. For combinational logic enumerate small truth tables or cover representative and boundary vectors. Allow settling before comparing with `!==` so unknown bits fail.
3. For sequential logic cover reset assertion and release, state progression and applicable hold, rollover or overlap cases. Drive away from the sampling edge and check after nonblocking updates. Bound all waits.
4. Follow examples/counter/tb.v for the optional labkit_vcd guard and match the dump filename to lab.json. Include stimulus, expected and observed values on failure. Emit success only after every check.
5. Use $run-lab-check on the affected lab. When authorized, demonstrate fault detection with a temporary faulty copy outside the checkout. Report coverage and any untested case.
