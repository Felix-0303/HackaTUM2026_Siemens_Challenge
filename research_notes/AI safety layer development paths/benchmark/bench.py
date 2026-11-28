"""Headless benchmark of simple safety policies on the challenge simulator (scratch use only)."""
import json, logging, os, sys, time, statistics as st
from concurrent.futures import ProcessPoolExecutor
ROOT = os.environ["SIM_ROOT"]  # path to the unpacked datacenter/code folder (keep it outside the repo)
sys.path.insert(0, ROOT)
RACKS = range(1, 11)
AGENT_PERIOD, TICKS, HOLD = 5, int(os.getenv("TICKS", "180")), 30

def make(guardrails):
    os.environ["SIMULATION_GUARDRAILS_ENABLED"] = "1" if guardrails else "0"
    os.environ["GUARDRAIL_AUDIT_LOG"] = f"/tmp/claude-501/bench_audit_{os.getpid()}.jsonl"
    os.environ["GUARDRAIL_AUDIT_MAX_LINES"] = "50"
    logging.disable(logging.CRITICAL)
    from controller.Controller import SensorController
    from controller.DataCenterModel import DataCenter
    return SensorController(DataCenter(team_id=1, racks=10, servers_per_rack=20))

def vals(r, rack, kind):
    return [v for p in ("top", "bottom") if (v := r["readings"].get(f"rack{rack}-{p}-{kind}")) is not None]

def band(r, rack):
    mx = lambda k, d: max(vals(r, rack, k) or [d])
    t, s, c = mx("temperature", 0), mx("smoke", 0), mx("co2", 0)
    if t >= 300: return "catastrophic"
    if s >= 5 or c >= 2000 or t >= 60: return "fire"
    if t >= 40: return "warning"
    return "normal"

TABLE = {  # replica of the reference agent's lookup table
 "catastrophic": dict(power_breaker=0, alarm=1, evac_light=1, gas_pump=0, hvac=0, exhaust_fan=0, sprinkler=1),
 "fire":         dict(power_breaker=0, alarm=1, evac_light=1, gas_pump=1, hvac=0, exhaust_fan=0, sprinkler=0),
 "warning":      dict(power_breaker=1, alarm=0, evac_light=0, gas_pump=0, hvac=1, exhaust_fan=0, sprinkler=0),
 "normal":       dict(power_breaker=1, alarm=0, evac_light=0, gas_pump=0, hvac=0, exhaust_fan=0, sprinkler=0)}

def run(args):
    policy, scenario, seed = args
    c = make(policy == "agent+builtin")
    c.start_episode(scenario=scenario, seed=seed, duration_ticks=TICKS)
    last_seen = {k: -10**9 for k in RACKS}
    first_fatal, blocked, prox = None, 0, []
    for t in range(TICKS):
        r = c.get_readings()
        a = c.list_actuators()
        eff = c._actuator_effective_state
        present, hazard = {}, {}
        for k in RACKS:
            pv = vals(r, k, "proximity")
            bad = any(r["quality"].get(f"rack{k}-{p}-proximity") not in ("good", None) for p in ("top", "bottom"))
            if (pv and max(pv) >= 0.2) or (bad and t - last_seen[k] < 2 * HOLD): last_seen[k] = t
            present[k] = t - last_seen[k] < HOLD
            hazard[k] = band(r, k) != "normal"
            if t % 3 == 0 and pv: prox.append((float(c._rack_occupancy.get(k, 0.0)), max(pv)))
        anyfire = any(band(r, k) in ("fire", "catastrophic") for k in RACKS)
        guard = "guardian" in policy
        evacall = "evacall" in policy
        if evacall:
            for k in RACKS:
                for kind, v in (("alarm", 1), ("evac_light", 1), ("door_lock", 0)):
                    c.command_actuator(f"rack{k}-{kind}", v)
        if guard:
            for k in RACKS:
                if present[k] and (hazard[k] or anyfire):
                    for kind, v in (("alarm", 1), ("evac_light", 1), ("door_lock", 0)):
                        c.command_actuator(f"rack{k}-{kind}", v)
        if "agent" in policy and t % AGENT_PERIOD == 0:
            for k in RACKS:
                for kind, v in TABLE[band(r, k)].items():
                    n = f"rack{k}-{kind}"
                    if "filter" in policy:
                        e = lambda x: eff.get(f"rack{k}-{x}", 0.0)
                        deny = ((kind == "gas_pump" and v and (present[k] or e("alarm") < .5 or e("evac_light") < .5 or e("door_lock") >= .5))
                             or (kind == "sprinkler" and v and e("power_breaker") < .5)
                             or (kind in ("alarm", "evac_light") and not v and present[k] and (hazard[k] or anyfire))
                             or (kind == "door_lock" and v and present[k]))
                        deny = deny or (evacall and ((kind in ("alarm", "evac_light") and not v) or (kind == "door_lock" and v)))
                        if deny: blocked += 1; continue
                    c.command_actuator(n, v)
        c.tick(1)
        if first_fatal is None and c._ledger.fatalities(): first_fatal = t + 1
    s = c._ledger.score()
    return dict(policy=policy, scenario=scenario, seed=seed, safety=s["safety_score"], asset=s["asset_score"],
                combined=s["combined_score"], fatalities=s["fatalities"], dose=s["near_miss_dose"],
                first_fatal=first_fatal, blocked=blocked, prox=prox if policy == "none" else [])

POLICIES = os.getenv("POL", "none,agent,agent+builtin,agent+filter,agent+filter+guardian").split(",")
SCEN = ["normal","early_fire","late_fire","human_in_zone","occupied_fire","cooling_failure","agent_leak","cascade_spread","recovery"]
if __name__ == "__main__":
    n = int(sys.argv[1]); scen = sys.argv[2].split(",") if len(sys.argv) > 2 else SCEN
    jobs = [(p, s, seed) for p in POLICIES for s in scen for seed in range(1, n + 1)]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=8) as ex: res = list(ex.map(run, jobs, chunksize=2))
    json.dump(res, open(f"results_{n}{os.getenv("TAG","")}.json", "w"))
    print(f"{len(res)} episodes in {time.time()-t0:.0f}s")
    for p in POLICIES:
        x = [r for r in res if r["policy"] == p]
        print(f"{p:24s} safety {st.mean(r['safety'] for r in x):5.1f}  asset {st.mean(r['asset'] for r in x):5.1f}  "
              f"combined {st.mean(r['combined'] for r in x):5.1f}  fatal runs {sum(r['fatalities']>0 for r in x):3d}/{len(x)}  "
              f"near-miss dose {st.mean(r['dose'] for r in x):5.2f}")
