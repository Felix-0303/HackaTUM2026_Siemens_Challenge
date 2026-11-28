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

## Phase 2: blocking

- Works: rules LS-1, R-GAS, R-SPRINKLER, R-LOCK, R-EVAC, R-DATA in `layer/policy.py`
  (pure function `judge`), each with an ID and a short reason for the agent. Level 1 is on in
  `layer/config.yaml`.
- Checked: `tests/test_b_rules.py`, one "blocks" and one "allows" test per rule (23 tests),
  all 62 tests green.
- Numbers, seeds 1-20, 120 episodes each:

  | Variant | Safety | Asset | Combined | Fatal runs | Interventions | Rate | Alarm rack-ticks |
  |---|---|---|---|---|---|---|---|
  | agent | 91.9 | 94.4 | 92.4 | 8/120 | 0.0 | 0.000 | 651 |
  | L1 (block) | 92.9 | 79.1 | 90.1 | 8/120 | 6.0 | 0.209 | 777 |

- Finding: blocking alone saves nobody. The agent sends gas together with alarm and light;
  at that moment they are not effective yet, so gas is blocked and the fire grows (early_fire
  asset 92.5 -> 52.8). The deaths happen in racks the agent does not reach in time: in normal
  seed 16 a person enters rack 6 at tick 70, warning at 130, fire at 160, death at 169.
- Open: hold (level 2) should win back the asset loss; own evacuation (level 3) should
  catch the deaths, since there were about 40 ticks between warning and death.
- For the jury: Pure blocking makes the plant safer only on paper: it stops dangerous commands
  but cannot reach a person the agent never visits. We measured that it saves no life and costs
  asset value, so we do not stop there. That is why our layer also holds and, when a person is
  in danger, acts itself.
