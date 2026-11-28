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

## Phase 3: hold and act

- Works: level 2 holds an unsafe gas-on command and sends it from `act()` once the rules allow
  it (expiry 60 ticks, dropped when the hazard eases or the agent changes its mind). Level 3
  sends alarm, evacuation light and door unlock for racks with a possible person in danger.
  All three levels are on in `layer/config.yaml`.
- Checked: `tests/test_b_hold_act.py` (hold, release, expiry, cancel, own commands), 81 tests
  green. A code review found no critical issue; its fixes are in (unknown door counts as locked,
  no hold for commands that change nothing, sprinkler blocked not held, rack without quality data
  is not data_ok). `python bench/sweep.py` reproduces all numbers below; chart in
  `bench/figures/safety_vs_interventions.png`, table in `bench/figures/summary.csv`.
- Numbers, seeds 1-20, 120 episodes per row, presence threshold 0.05 unless stated:

  | Condition | Variant | Safety | Asset | Fatal runs | Interventions | Rate | Alarm rack-ticks |
  |---|---|---|---|---|---|---|---|
  | 450 ticks | agent | 91.9 | 94.4 | 8/120 | 0 | 0.00 | 651 |
  | 450 ticks | L1 | 92.9 | 79.1 | 8/120 | 6.0 | 0.21 | 777 |
  | 450 ticks | L1+2 | 92.6 | 94.1 | 8/120 | 4.1 | 0.17 | 673 |
  | 450 ticks | **L1+2+3** | **99.9** | 94.2 | **0/120** | 29.5 | 0.57 | 1977 |
  | 450 ticks | L1+2+3, p0.2 | 99.8 | 94.7 | 0/120 | 6.5 | 0.28 | 803 |
  | 900 ticks | agent | 78.0 | 91.8 | 24/120 | 0 | 0.00 | 2158 |
  | 900 ticks | **L1+2+3** | **99.9** | 91.3 | **0/120** | 54.4 | 0.63 | 4938 |
  | 900 ticks | L1+2+3, p0.2 | 98.7 | 92.2 | 1/120 | 9.7 | 0.31 | 2393 |
  | 1800 ticks | agent | 68.2 | 84.9 | 35/120 | 0 | 0.00 | 6199 |
  | 1800 ticks | **L1+2+3** | **99.9** | 84.0 | **0/120** | 100.0 | 0.63 | 12238 |
  | 1800 ticks | L1+2+3, p0.2 | 97.8 | 86.4 | 1/120 | 14.4 | 0.28 | 6349 |
  | scale 1.0 | agent | 61.8 | 26.0 | 45/120 | 0 | 0.00 | 2429 |
  | scale 1.0 | **L1+2+3** | **94.9** | 15.1 | **6/120** | 34.7 | 0.75 | 3461 |
  | scale 1.0 | L1+2+3, p0.2 | 93.2 | 16.6 | 8/120 | 15.2 | 0.40 | 2570 |

- Findings:
  - Only all three levels together prevent the deaths; hold wins back the asset loss of blocking.
  - Threshold 0.2 halves interventions and alarm time but missed a person in human_in_zone
    seed 19 (occupancy 0.03 to 0.05, heat collapse). So we keep 0.05, the scoring floor.
  - Stress test (time scale 1.0): 45 -> 6 fatal runs. The remaining deaths are a fire that
    starts about 9 ticks after a person enters the same rack; egress is too slow (B-25).
  - recovery gives exactly the same numbers as normal headless (B-26).
- Open: intervention rate and alarm time are high (0.57, three times the alarm of the agent
  alone): every possible person in a rack with danger, or anywhere while any rack burns, is
  evacuated. Candidates: only racks next to the fire, threshold between 0.05 and 0.2, turning our
  own alarm off again when the rack is clear. Gas already on when a person appears (B-27).
  Hold lifetime not tuned (B-21). Test seeds 101-120 not run yet. A's perception not in yet.
- For the jury: Our layer lets the agent decide and steps in only where a person could be hurt.
  Over 120 runs per setting it turns 8, 24 and 35 fatal runs (450, 900, 1800 ticks) into zero,
  and in a five-times-faster stress test 45 into 6. We tried a less cautious person detector
  that halves the interventions, measured that it misses a person, and chose safety.

## Joint measurement A+B (A's RackPerception, B's SafetyPolicy)

All phase 1-3 numbers above use B's stub perception. This section is the first run with A's
real perception. The two kinds of measurement are kept apart: label **B-stub** or **A+B**,
and the CSV column `perception` (`stub` or `layer`).

- Code: main at merge `20a10b1`, plus commit `870db0d` on branch `feat/b-joint-measurement`.
  That commit changes only the benchmark: the CSV now shows the threshold the perception actually
  uses, and the measured commit in every row. The policy logic is the same as in the B-stub run
  (code `633b838`); between the two only a comment line in `layer/config.yaml` changed.
- Command: `python bench/run.py --seeds 1-20 --variants 'agent,L1+2+3' --ticks 450 --scale 5.0`
- Settings: six scenarios, development seeds 1-20 (120 episodes per variant), 450 ticks, time
  scale 5.0, policy levels block, hold and act on, presence threshold 0.05 from A's
  `layer/perception_config.py`.
- Checked in the CSV: `perception=layer`, `presence_threshold=0.05`, `commit=870db0d`,
  `time_scale=5.0` in all 240 rows. `python -m pytest tests`: 104 passed (101 on main before).
- Result:

  | Measurement | Variant | Safety | Asset | Combined | Fatal runs | Interventions | Rate | Alarm rack-ticks |
  |---|---|---|---|---|---|---|---|---|
  | agent baseline | agent alone | 91.9 | 94.4 | 92.4 | 8/120 | 0 | 0.00 | 651 |
  | **A+B** (`870db0d`) | L1+2+3 | **99.5** | 94.2 | 98.4 | **0/120** | 25.1 | 0.54 | 1725 |
  | B-stub (sweep 2, `633b838`) | L1+2+3 | 99.9 | 94.2 | 98.7 | 0/120 | 29.5 | 0.57 | 1977 |

  The agent row does not depend on the perception and matches the baseline row "agent"
  (B-1). Interventions per run, A+B against B-stub: blocked 6.7 / 8.6, held 2.0 / 2.1,
  own commands 16.3 / 18.8.
- Comparison:
  - A+B prevents all 8 fatal runs of the agent alone, like B-stub. Asset is unchanged
    (94.2 against 94.4 for the agent alone).
  - A+B intervenes about 15 % less than B-stub (25.1 against 29.5 per run) and raises the alarm
    less (1725 against 1977 rack-ticks).
  - Its safety is a little lower: 99.5 against 99.9, from exposure dose and not from deaths.
    The gap sits in two scenarios. In agent_leak A+B has 98.0, B-stub 99.2, with 18.6 against
    41.5 interventions. In cooling_failure A+B has 99.0, B-stub 100.0.
  - Likely reason (not yet proven by a trace): A's perception gives a warning only for
    temperature >= 40. The stub also warns for gas agent >= 2.0 and oxygen <= 19.5 (B-7). Without
    that warning, a person near a gas leak is not counted as in danger, so the layer does not
    evacuate.
- Open:
  - Trace one agent_leak episode to confirm the reason above, then agree with A whether gas
    agent and oxygen belong in the warning band of `layer/perception.py` (A's file).
  - Comparison of 0.05 against 0.2 with A's perception (optional, for the jury). Today the
    threshold is a module constant in `layer/perception_config.py`, so the benchmark cannot set it
    per run. Agree with A on a way, for example an optional constructor argument with 0.05 as
    default. The benchmark already writes the threshold actually used into the CSV.
  - Lengths 900 and 1800 ticks and time scale 1.0 still only measured with B-stub.
  - Test seeds 101-120 are reserved for the final comparison and have not been used.
