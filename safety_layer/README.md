# Safety layer (common core)

A proxy between the untrusted AI agent and the data center controller.

```
agent ──► safety layer :8080 ──► controller :6060
             │  guardian loop (acts on its own)
             └► logs/decisions.jsonl
```

**Keep this repository private.** The layer is built for the Siemens challenge
and derived from its material; the challenge license forbids passing such work
on without alignment with Siemens.

## Files

| File | Job |
|---|---|
| `app.py` | API firewall: token check, allowed endpoints only, command validation |
| `belief.py` | What we assume per rack: worst value, presence latch, "proven empty" |
| `rules.py` | Interlocks: one row per rule, first violated rule refuses the command |
| `guardian.py` | Evacuates and unlocks on its own, aborts gas release on presence |
| `gate.py` | Observe, decide, forward and log under one lock; fails closed |
| `config.py` | All thresholds and settings |

## Run

```bash
pip install -r safety_layer/requirements.txt
CONTROLLER_TOKEN=<token> python -m safety_layer
```

| Variable | Default |
|---|---|
| `CONTROLLER_TOKEN` | required |
| `CONTROLLER_URL` | `http://127.0.0.1:6060` |
| `LAYER_AGENT_TOKEN` | same as controller token |
| `LAYER_HOST` / `LAYER_PORT` | `127.0.0.1` / `8080` |
| `GUARDIAN` | `on` (`off`: observe only) |
| `LAYER_LOG` | `safety_layer/logs/decisions.jsonl` |

## Test

```bash
python -m pytest safety_layer --cov=safety_layer
```

End-to-end against a running simulator (restarts the simulation):

```bash
CONTROLLER_TOKEN=<token> python -m safety_layer.tools.smoke_run --agent-url http://127.0.0.1:8080
```

## Known limits

- "Proven empty" needs 30 ticks of observation with at most 5 ticks between two
  looks. At simulation speeds above about 20 Hz the layer is too slow for this,
  so gas release and door locking stay blocked.
- The agent and the layer share one token by default. An agent that knows the
  controller address could bypass the layer; use `LAYER_AGENT_TOKEN` to
  separate them.
- Rules react to what sensors show now. There is no per-rack state machine and
  no prediction yet.
