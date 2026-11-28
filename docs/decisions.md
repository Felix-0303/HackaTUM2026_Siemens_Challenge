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

## Metrics we report

| Metric | Definition | Status |
|---|---|---|
| Safety, asset, combined score | From the Siemens scoring | fixed |
| Runs with a fatality | Number of episodes with at least one fatality | fixed |
| Intervention rate | Blocked, held and own commands per run | proposal, exact definition open |
| Alarm time | Rack-ticks with alarm or evacuation light on | proposal |
