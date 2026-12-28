---
name: run-gui-check
description: "Use for desktop GUI regression checks, lab discovery or Tk simulation evidence. Skip for CLI-only runs, static UI review or untrusted HDL."
---

# Run GUI Check

1. Read scripts/check_gui.py and the GUI job in .github/workflows/ci.yml. Confirm the examples and temporary fixtures are trusted. Use a disposable environment with the requested verified wheel installed, Tk, Icarus and a display. Leave GTKWave optional.
2. From the repo root run `python -I scripts/check_gui.py` using that environment. On headless Linux use `xvfb-run -a python -I scripts/check_gui.py`. If Tk or a display is unavailable, record the missing prerequisite and leave desktop behavior unverified.
3. Compare discovered manifests against examples/*/lab.json. Check the script output and assertions for trust reset, language and theme changes, PASS/FAIL/ERROR, timeout, log, parsed JSON and fresh VCD exports. Investigate mismatches without weakening the expected set.
4. For requested manual checks launch `hdl-labkit-gui` and exercise selection, responsiveness or GTKWave separately. Capture only requested app-window evidence and review for private information.
5. Report OS, wheel identity, Tk and simulator versions, checked labs and failure details. Distinguish automation, visually observed behavior and untested external tools.
