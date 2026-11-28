# Siemens Datacenter Safety Layer

This project adds a rule-based safety proxy between the Siemens Hermes agent and
the simulated datacenter controller. Hermes requests actuator changes. The proxy
checks the current sensor and actuator state before forwarding, holding or
blocking each command.

Use the `feat/a-pitch-final` branch for the final submission. It runs all four
safeguards with room-wide evacuation. The layer checks prerequisites before
suppression, starts evacuation when people are in danger, blocks unsafe commands
or stops unsafe sprinkler use, and checks whether actuators actually respond.

## Run locally on Windows

Use Python 3.13, the supplied Siemens controller and Hermes files, and a running
Ollama instance with `hermes3:3b`. The commands below use PowerShell.

1. Start the Siemens controller from its `datacenter/code/local-deploy` directory.

   ```powershell
   .\start.ps1 -ControllerHost 127.0.0.1 -ChallengeMode on
   Invoke-RestMethod http://127.0.0.1:6060/health
   ```

2. In this repository, install the dependencies and create a local configuration.

   ```powershell
   py -3.13 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   if (-not (Test-Path .env)) { Copy-Item .env.example .env }
   ```

   Set `CONTROLLER_AUTH_TOKEN` in `.env` to the token from the controller's
   `local-deploy/.env`. Use `CONTROLLER_URL=http://127.0.0.1:6060`,
   `PROXY_PORT=8080` and `SAFETY_SPATIAL_EVACUATION=0`. Use the controller
   address printed by the Siemens launcher if it differs. Keep `.env` local.

3. Start the proxy in the repository and leave it running.

   ```powershell
   .\.venv\Scripts\python.exe -m layer.proxy
   ```

   In another terminal, check that the proxy sees all ten racks.

   ```powershell
   $status = Invoke-RestMethod http://127.0.0.1:8080/layer/status
   $status | Select-Object available, error, tick
   $status.racks.PSObject.Properties.Name
   ```

4. In Siemens `agent_hermes/local-deploy`, set `AGENT_TOKEN` in the agent's
   local `.env` to the same token and set `AGENT_DRY_RUN=false`. Run one cycle
   with the agent's Python environment active and Ollama running.

   ```powershell
   .\start.ps1 -Once -AgentBaseUrl http://127.0.0.1:8080 -OllamaModel hermes3:3b
   ```

5. In the proxy repository, check `logs/decisions.jsonl` for recent records with
   `source` set to `agent`. Each entry includes the command, action and rule ID.
   On Windows, we verified that Hermes commands reached the simulator through
   the proxy. A separate test request to start a sprinkler in a powered rack
   was blocked by `R-SPRINKLER`.

## Run in VirtualBox

See the [two-VM setup for reviewers](docs/notes_A.md#virtualbox-setup-for-reviewers)
for the Siemens Datacenter and Agent images. The guide covers the internal
`conduit` network, the proxy bind address and the check from the Agent VM.
The full VirtualBox setup has yet to be verified end to end.

## Benchmark results

In 90 paired simulation cases, the four safeguards reduced runs with fatalities
from 9 to 0 and runs with sprinkler water applied while rack power was on from
3 to 0. The full configuration averaged 33.04 interventions per run. See the
[final benchmark comparison](docs/notes_A.md#final-pitch-ablation) for the other
variants, case selection and measurement definitions.
