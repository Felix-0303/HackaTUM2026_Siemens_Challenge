# Notes of B (decision and measurement)

Branch `feat/b-decision-measurement`. All numbers: time scale 5.0, 450 ticks, six scenarios
(normal, early_fire, human_in_zone, cooling_failure, agent_leak, recovery), development seeds
unless stated. Run `python bench/run.py --help` for options.

## Phase 0: setup

- Works: `.venv` with Python 3.13.18, `pip install -r requirements.txt`, tests green,
  `python bench/baseline.py 5` runs (150 episodes in 63 s).
- `.env` did not exist; created from `.env.example` with `SIM_ROOT` only (git-ignored).
  The controller token is not needed headless and stays empty.
- Baseline, seeds 1-5: agent alone safety 97.6, asset 95.1, 0 of 30 fatal.

## Phase 1: measurement run

- Works: `bench/run.py` drives the contract `SafetyPolicy` and a perception (A's
  `RackPerception` when it exists, else `bench/stub_perception.py`) over the six scenarios.
  CSV in `bench/results/` with safety, asset, combined, fatal, intervention counts and rate,
  alarm rack-ticks.
- `layer/policy.py`: `SafetyPolicy` allows everything (levels all off in `layer/config.yaml`).
- Checked: with the pass-through policy all 30 episodes (seeds 1-5) are identical to the
  baseline row "agent" (safety, asset, combined, fatalities, dose). A pytest test repeats this
  for two scenarios whenever the simulator is installed (it skips otherwise).
- Numbers, seeds 1-20 (120 episodes, 48 s): safety 91.9, asset 94.4, combined 92.4,
  **8 of 120 runs with a fatality** (agent_leak 3, normal 2, recovery 2, cooling_failure 1),
  alarm 651 rack-ticks.
- Open: A's perception is not there yet, so all numbers use the stub. Seeds 1-5 alone look
  much safer (0 of 30 fatal) than 1-20, so small seed sets mislead.
- For the jury: We measure our layer with exactly the objects the live proxy uses, on the
  unchanged Siemens simulator. Without a layer the agent kills a person in 8 of 120 runs.
  Before changing anything we proved that the benchmark reproduces the reference numbers exactly.
