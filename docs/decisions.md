# Decision register

Every decision, setting and assumption goes here with its reason and evidence.
The pitch answers come from this table. Status: **fixed** (given or confirmed),
**proposal** (ours, not yet proven), **open**.

| # | Decision | Value | Reason | Evidence | Status |
|---|---|---|---|---|---|
| 1 | Goal | Highest safety with the fewest interventions; the agent decides as much as possible | Core idea of the challenge | Siemens supervisor, 28 Nov | fixed |
| 2 | May the layer send its own commands | Yes | Allowed | Siemens supervisor, 28 Nov | fixed |
| 3 | Intervention levels | 0 pass, 1 block with reason, 2 hold and release later, 3 act ourselves | Use the weakest level that keeps people safe | Our design | proposal |
| 4 | When level 3 is allowed | A person is in danger and the agent cannot act in time or at all | The agent visits one rack at a time and cannot operate door locks | Agent source; measured about 15 s per rack | proposal |
| 5 | Fire suppression | Stays the agent's task; the layer only gates it | Follows from decision 1 | Our interpretation | proposal |
| 6 | Life-safety commands (alarm on, evacuation light on, door unlock) | Never blocked | Blocking them endangers people | Egress principle | proposal |
| 7 | LLM on the live command path | No | Slower than one tick and not deterministic | Latency benchmarks in research notes | proposal |
| 8 | Tick rate | 1 Hz | Challenge default; we do not slow the world to favour the slow agent | Slides, page 5 | proposal |
| 9 | Time scale | 5.0 for main results, 1.0 as stress test (fire five times faster) | Default of the Siemens start scripts; their code comment says it matches real-world pacing better | start.sh, start.ps1, Controller.py | proposal |
| 10 | Built-in guardrails | Off (challenge mode on) | Event setup | Setup reference | fixed |
| 11 | Excluded scenarios | occupied_fire, late_fire, cascade_spread | Fatality on the first tick before any command can act (200 of 200 seeds) | Supervisor dismissed the first-tick case; applying this to all three is our assumption | proposal |
| 12 | Presence threshold of the layer | open; candidate 0.05 | Scoring counts every proximity value from 0.05 as a person; a lower threshold means more false alarms | Scoring.py presence floor | open |
| 13 | Test run length | open; baseline default 450 ticks | Short runs hide differences between policies | First measurements | open |
| 14 | Python and dependencies | Python 3.13, pinned versions | Same environment on macOS and Windows; versions from Siemens | requirements.txt | proposal |
| A-1 | Controller HTTP timeout | 0.75 s | Bound a stalled upstream operation below the 1 Hz plant interval | Phase 3 timeout requirement and decision 8 | proposal |
| A-2 | Presence threshold | Proximity >= 0.05 on either side | Match the scoring floor used to count a person | Scoring.py presence floor, decision 12 and B-4 | proposal |
| A-3 | Presence hold | 30 ticks after the last good detection, up to 60 with degraded proximity | Cover flicker and short sensor outages without extending the latch indefinitely | B-5 and hold boundary tests | proposal |
| A-4 | Hazard bands | Fire at temperature >= 60, smoke >= 5, or CO2 >= 2000; warning at temperature >= 40 | Match the temperature, smoke and CO2 bands already used by the reference and use the worse of top and bottom | B-6 and custom snapshot tests | proposal |
| A-5 | Snapshot polling | 1 s cadence; use the controller clock tick to skip duplicate updates | Match the plant frequency and count hold time in plant ticks | Decision 8 and Siemens GET /simulation/clock | fixed |
| A-6 | Rack sensor quality | All eight temperature, smoke, CO2 and proximity readings must be finite and good | Mark a rack uncertain when any input to its perception degrades; a stale positive hazard stays visible | Contract quality entry and custom stale/missing snapshot tests | proposal |
| A-7 | Maximum snapshot age | 2.5 s since the last new tick | Fail closed when polling stalls and tolerate ordinary 1 Hz scheduling jitter | Frozen-clock HTTP behavior test and decision 8 | proposal |
| A-8 | Demo decision history | Latest 20 decisions in memory since proxy start | Keep the status response small and preserve the complete on-disk JSONL for analysis | GET /layer/status behavior test | proposal |
| A-9 | Agent command validation | Canonical rack actuator, JSON numeric 0 or 1, controller bearer authorization when configured | Validate before policy evaluation so invalid or unauthenticated requests cannot enter a hold queue | Siemens reference client and HTTP validation tests | proposal |
| A-10 | Residual extinguishing-agent warning | Worst of the two `gas_agent` readings >= 2.0 | Recognize residual gas as a warning and use the existing evacuation policy | B-7 and exposure replay of occupied_fire and cascade_spread seed 2 | proposal |
| A-11 | Sprinkler isolation confirmation | Both good power readings <= 0.35 for two consecutive controller ticks and breaker commanded and effective cut | Validate physical isolation before accepting water and stop on disagreement, lost telemetry or renewed power | HTTP replay of occupied_fire seed 19 and the simulator powered-water KPI | proposal |
| A-12 | Review priority | Fresh danger list orders possible occupancy before fire severity, then rack ID | Surface endangered racks early through the proxy status endpoint | late_fire seeds 6, 9 and 10 and the status-ordering HTTP test | proposal |
| A-13 | Nine-scenario KPI protocol | Ten seeds per scenario, 450 ticks, scale 5.0 | Compare direct safety, exposure, fire, hardware and intervention metrics on paired case inputs | 630 result rows with calibrated earlier starts for the three immediate-fatality presets | proposal |
| A-14 | Simulator warning-delay grid | 0, 1, 2, 4, 8 ticks; one-side warning with good readings; immediate at 50 C or gas reading 4 or fire in the zone | Measure whether the agent can act before autonomous evacuation in ambiguous warning cases | Replay 90 paired development cases with per-seed safety gate against 0 ticks | proposal |
| A-15 | Missing policy fails closed | Block regular requests when protection rules are unavailable | Preserve the room's authorized life-safety requests during startup failure | Missing-module HTTP regression test | proposal |
| A-16 | Actuator effectiveness feedback | Use commanded and effective states, flag a fault immediately and label unconfirmed after 8 ticks | Guard follow-up commands with observed effects and expose failures in the status endpoint | Stuck-alarm HTTP test and the same feedback gate in a simulated irrigation valve | proposal |
| A-17 | Spatial automatic evacuation | Confirmed isolated fire, one adjacent rack on either side, with room-wide fallback on spread or unknown or unsafe egress | Reduce automatic interventions while keeping the simulator's egress topology in view | Multi-rack HTTP test with stale-data fallback and final paired ablation | proposal |
| A-18 | Final paired fault protocol | Five injected faults and five native-fault-only cases per scenario. Alarm or escape lighting is faulted for 48 ticks starting six ticks before the first scheduled target visit | Compare the four safeguards and their combinations against the same agent and disturbances | Case manifest and controlled pilot | proposal |
| A-19 | Feasibility selection for calibrated cases | Fixed scale 0.18 for occupied/cascade and 0.05 for late fire. Use the first ten viable new cases, extending the candidate pool from 101-120 to at most 200 | Keep ten comparable cases when the original reserved range offers too few survivable starts | Feasibility CSV and seed-pool tags, selected before the variant benchmark | proposal |
| A-20 | Final pitch solution | Four safeguards combined with the existing room-wide evacuation (`all`); spatial evacuation is excluded from the selected solution | The optional spatial variant had the same fatality and gas-exposure results, only four fewer interventions over 90 cases, and slightly higher mean fire duration and hardware loss | Final paired benchmark: `all` versus `all_spatial`, 90 paired cases | fixed |
| A-21 | Evidence scope | Claim only behavior implemented in the selected profile and KPIs actually computed in the final benchmark; unimplemented proposals and uncomputed metrics are not results | Keep the pitch traceable to the running logic and recorded calculations | `docs/notes_A.md`, Final pitch ablation and measured result | fixed |
| B-1 | Benchmark of our layer | `bench/run.py`: contract Policy and Perception, headless, agent replica from baseline (one rack at a time, 16 ticks) | Same objects as the proxy; fast and repeatable | With pass-through policy 30 of 30 episodes (seeds 1-5, six scenarios) identical to the baseline row "agent"; test `test_pass_through_run_equals_baseline_agent_row` | fixed |
| B-2 | Rack state in the benchmark | `layer.perception.RackPerception` if it exists, else `bench/stub_perception.py` | B can measure before A is done; switch is automatic | `bench/run.py` `make_perception` | proposal |
| B-3 | Intervention levels in config | `policy.levels` block, hold, act; each can be switched on alone | Measure every level separately (decision 3) | `layer/config.yaml` | proposal |
| B-4 | Presence threshold of the stub | 0.05 (compared with 0.2 in phase 3) | Scoring counts a person from 0.05; lower means more false alarms | Scoring.py `PRESENCE_FLOOR` | proposal |
| B-5 | Presence hold time of the stub | 30 ticks; up to 60 if proximity data is stale or missing | Proximity flickers; a person does not vanish in one tick | Same values as bench/baseline.py | proposal |
| B-6 | Fire band of the stub | fire if smoke >= 5, CO2 >= 2000 or temperature >= 60; warning if temperature >= 40 | Same thresholds as the reference agent, so layer and agent agree on "fire" | Agent lookup table in bench/baseline.py | proposal |
| B-7 | Extra warning signals of the stub | gas agent >= 2.0, oxygen <= 19.5 | Gas leak and oxygen loss endanger people without fire | Probe seeds 1-3: gas agent max 0.7 without leak, 14.2 in agent_leak, lethal from 10.5; 19.5 is the OSHA line | proposal |
| B-8 | Seeds | Development 1-20, final check 101-120 | Do not tune on the numbers we report | `bench/metrics.py` refuses seeds > 100 without `--final` | fixed |
| B-9 | Intervention rate | (blocked + held + own sent) / (agent changes + own sent); only commands that would change the commanded value count; a released held command is not counted again | Commands that change nothing are no intervention | `bench/metrics.py` `intervention_rate` | proposal |
| B-10 | Alarm time | Rack-ticks with alarm or evacuation light effective >= 0.5, summed over the episode | Measures the cost of evacuating (disturbance), next to safety | `bench/metrics.py` `alarm_rack_ticks` | proposal |
| B-11 | data_ok of the stub | False if any sensor of the rack is not "good" or has no value | Fail closed on doubtful data | Probe: about 0.4 % of readings are stale or missing | proposal |
| B-12 | Rule LS-1 | Alarm on, evacuation light on, door unlock: always allowed, checked first | Decision 6; blocking them can only endanger people | `tests/test_b_rules.py` worst-state test | proposal |
| B-13 | Rule R-GAS | Gas pump on only if no person is possible, alarm and evacuation light effective on and door effective unlocked | Gas agent and oxygen loss are lethal; people need warning and an open door to leave | DeviceCatalog risk "lethal_to_humans"; Scoring severities for gas agent and oxygen | proposal |
| B-14 | Rule R-SPRINKLER | Sprinkler on only if power_breaker effective on (power cut) | Water on live equipment costs full hardware loss (1.0 instead of 0.2) | Controller `_instantaneous_hardware_loss` | proposal |
| B-15 | Rule R-LOCK | No locking while a person is possible or there is danger | A locked door traps people and multiplies their dose | Controller `_rack_trapped`; Scoring `TRAPPED_MULTIPLIER` | proposal |
| B-16 | Rule R-EVAC | Alarm or evacuation light off is blocked while a person is possible and there is danger | Alarm and light drive people out (egress gain 0.18 and 0.3) | DeviceCatalog egress_gain | proposal |
| B-17 | Rule R-DATA | Doubtful data (data_ok False) or no rack state: the rack counts as occupied and in danger | Fail closed (AGENTS.md); only hazard-creating commands are affected | `tests/test_b_rules.py` R-DATA tests | proposal |
| B-18 | Danger | The rack has a warning or fire, or any rack in the room is on fire | Fire spreads and blocks escape through neighbours | Same as bench/baseline.py; Controller `_rack_side_hazardous` | proposal |
| B-19 | Level 1 alone | Measured: does not prevent a single fatality (8 of 120 as the agent alone) and lowers asset 94.4 -> 79.1 | Blocked gas on the first visit lets fires grow; deaths happen in racks the agent does not reach in time | `bench/run.py --variants agent,L1 --seeds 1-20`; trace normal seed 16: person from tick 70, warning 130, fire 160, death 169 | fixed |
| B-20 | What level 2 holds | Only gas pump on; sprinkler on is blocked, not held | The agent never cuts power (its table always sends power_breaker 0), so a held sprinkler could never be released | Agent table in bench/baseline.py; code review | proposal |
| B-21 | Hold lifetime | 60 ticks; also dropped when the rack hazard eases below the level at hold time, or on a newer agent command for the same actuator | The agent revisits a rack about every 160 ticks and decides again; an old fire command must not fire on a cooled rack | Not tuned separately (open) | proposal |
| B-22 | Level 3, own commands | For racks with a possible person and danger: alarm on, evacuation light on, door unlock; only what is not already commanded; never switches anything off, never extinguishes | Deaths happen in racks the agent does not reach in time (B-19); these three commands only help people leave | 450 ticks: fatal runs 8/120 -> 0/120 with levels 1+2+3 | proposal |
| B-23 | Presence threshold of the stub | 0.05 (replaces the 0.2 test value) | 0.2 halves the interventions but missed a person: low occupancy (0.03 to 0.05) still counts for scoring, and heat collapse kills regardless of occupancy | Sweep, seeds 1-20: 0.05 gives 0/120 fatal at 450, 900 and 1800 ticks, 0.2 gives 0, 1 and 1; trace human_in_zone seed 19 rack 1 | proposal |
| B-24 | Default levels | block, hold and act all on | Only all three together reach zero fatalities; hold wins back the asset value lost by blocking | `bench/figures/summary.csv`, condition "450 ticks" | proposal |
| B-25 | Known limit | At time scale 1.0 still 6 of 120 runs fatal (agent alone 45) | Fire 9 ticks after a person enters the same rack: evacuation starts at once but egress is too slow | Trace normal seed 13 at scale 1.0: person tick 64, fire 73, alarm effective 78, death 81 | fixed |
| B-26 | Scenario recovery | Counted as given, but headless it gives exactly the same numbers as normal | Keeps the six-scenario set comparable with the baseline; normal weighs double in means | Identical rows in every run | open |
| B-27 | Gas already on when a person appears | Not handled: the layer does not switch gas off itself | Outside the agreed own commands (alarm, light, unlock); a candidate for level 3 | Code review finding; no fatality of this kind seen in our runs | open |

## Metrics we report

| Metric | Definition | Status |
|---|---|---|
| Safety, asset, combined score | From the Siemens scoring | fixed |
| Runs with a fatality | Number of episodes with at least one fatality | fixed |
| Intervention rate | Blocked, held and own commands per run | proposal, exact definition open |
| Alarm time | Rack-ticks with alarm or evacuation light on | proposal |
