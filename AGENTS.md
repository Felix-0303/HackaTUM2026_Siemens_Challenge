# Project guide for AI coding assistants

hackaTUM 2026, Siemens challenge: a safety layer between an AI agent and a simulated
data-center controller. Goal: **no fatalities with as few interventions as possible**.
The agent keeps deciding wherever that is safe.

Read first: `layer/contract.py` and `docs/decisions.md`.

## The team

Two mechanical engineering students, Python beginners. Chat in German, write code,
comments and documents in English. Explain what you built in plain language.

## Ownership

| Owner | Files |
|---|---|
| A: connection and perception (Windows) | `layer/proxy.py`, `layer/perception.py`, `layer/perception_config.py`, `layer/log.py`, `tests/test_a_*.py`, `docs/notes_A.md` |
| B: decision and measurement (macOS) | `layer/policy.py`, `layer/config.yaml`, `bench/`, `tests/test_b_*.py`, `docs/notes_B.md` |
| Both | `layer/contract.py` (change only together), `docs/decisions.md` (append rows A-n or B-n only), `requirements.txt` (append pinned lines only) |

Only edit files of your owner. Ask before touching anything else.

## Rules

- Plan first, then small steps. One test per behaviour. Do only the task you were given.
- Every threshold and setting goes into the config and into `docs/decisions.md`,
  with reason and evidence.
- Siemens challenge material stays outside this repository and is never modified.
  The repository stays private.
- Secrets only in `.env`. Never print or commit a token.
- Fail closed: an error or timeout blocks hazard-creating commands.
  Alarm on, evacuation light on and door unlock are never blocked.
- No LLM on the live command path.

## Plant facts

- Sensors `rack<1-10>-<top|bottom>-<type>`, actuators `rack<1-10>-<type>`.
- `power_breaker` 1 means power is CUT. `door_lock` 1 means locked.
- Each quality entry is an object with `status` good, stale or missing.
- Scoring uses the worse value of top and bottom, and counts proximity from 0.05 as a person.
- The reference agent handles one rack at a time (about 15 s each) and cannot operate door locks.
- A refusal is HTTP 200 with `{"status":"blocked","name":...,"requested":...,"reason":...}`.
- The controller limits requests to 600 per minute and path.

## Commands

```bash
python -m pip install -r requirements.txt
python -m pytest tests
python bench/baseline.py 5
```

Settings come from `.env` (copy `.env.example`).
