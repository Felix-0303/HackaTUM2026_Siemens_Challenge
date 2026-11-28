# Person A · Connection and perception

## Phase 0 · Windows setup

- Working — The A branch starts from the current main branch in a local clone outside OneDrive. Python 3.13.17 runs in the project virtual environment. The unchanged Siemens controller listens on loopback at 1 Hz with time scale 5.0 and challenge mode enabled.
- Verification — `GET /health` returned HTTP 200. `python -m pytest tests` passed all 62 tests with `SIM_ROOT` set. `python bench/baseline.py 1 early_fire` completed all five baseline policies over 450 ticks.
- Open — The Hermes agent through the proxy is the next integration check. The Windows demo uses the local Siemens package and its generated credentials.

**For the jury.** We can run the Siemens simulation on Windows. The same simulator runs the live controller and our headless baseline. We now have a reproducible early-fire comparison before any intervention from the proxy.

## Phase 1 · Proxy and command log

- Working — Start with `python -m layer.proxy`. It listens on the loopback port from `.env`, forwards controller requests, and appends one JSON record for each agent command to `logs/decisions.jsonl`.
- Verification — `python -m pytest tests` passed all 64 tests with `SIM_ROOT` set. Forwarded `GET /health` returned HTTP 200. The unchanged Hermes agent used `AGENT_BASE_URL=http://127.0.0.1:8080` and issued actuator commands during live `early_fire`, seed 1. The log recorded the commands and the controller tick.
- Open — The next phase connects rack perception and the contract policy to the proxy.

**For the jury.** The reference agent talks to our proxy using the same controller API. We can trace every actuator request to its tick and see what the proxy decided. The live early-fire run verified that this works with the original agent.

## Phase 2 · Rack perception and policy

- Working — The proxy takes a snapshot once per plant tick, updates all ten racks, and then runs the contract policy. Policy calls and command writes share one lock. The layer sends an autonomous command only when its value differs from the last commanded value.
- Verification — `python -m pytest tests` passed all 75 tests with `SIM_ROOT` set. Custom snapshots covered both rack sides, stale and missing sensor data, the two hold limits, and the difference between commanded and effective values. On the live simulator, the proxy blocked sprinkler activation while rack power was on with rule `R-SPRINKLER`.
- Open — Qualify the proposed thresholds with more seeds and combine autonomous action rules with B after branch review.

**For the jury.** Each rack uses the more hazardous reading from its two sides. A recent presence detection is kept briefly, with a bounded extension when proximity sensors degrade. The proxy uses the same perception and policy as the benchmark.
