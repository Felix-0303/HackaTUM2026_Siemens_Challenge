# Person A · Connection and perception

## Phase 0 · Windows setup

- Working — The A branch starts from the current main branch in a local clone outside OneDrive. Python 3.13.17 runs in the project virtual environment. The unchanged Siemens controller listens on loopback at 1 Hz with time scale 5.0 and challenge mode enabled.
- Verification — `GET /health` returned HTTP 200. `python -m pytest tests` passed all 62 tests with `SIM_ROOT` set. `python bench/baseline.py 1 early_fire` completed all five baseline policies over 450 ticks.
- Open — The Hermes agent through the proxy is the next integration check. The Windows demo uses the local Siemens package and its generated credentials.

**For the jury.** We can run the Siemens simulation on Windows. The same simulator runs the live controller and our headless baseline. We now have a reproducible early-fire comparison before any intervention from the proxy.
