# Acting Safely Under Sensor and Actuator Uncertainty in a 1 Hz Plant: Sensor Validation, Verified Absence, Actuator Feedback, Asymmetric-Risk Decisions, Short-Horizon Prediction

Research date: 2026-11-28. Conventions: **Cited Findings** are facts taken from the linked source. "(secondary)" marks a non-authoritative source such as a vendor or practitioner blog, "(conflicting)" marks sources that disagree, and "(unverified)" marks a claim not checked against the primary text. **Inferences** are this researcher's interpretation or derivation and carry no outside citation. Library versions and release dates come from the PyPI JSON API, queried on 2026-11-28.

---

## 1. Industrial sensor validation: quality flags, range/rate/flat-line checks, cross-sensor plausibility, voting, drift detection, health scores

### Takeaway
The simplest robust stack is a per-reading **validity gate**, evaluated in this order: quality flag/age → range → rate-of-change → flat-line. Cross-sensor checks come next: a median of redundant or analytically related signals, plus a deviation alarm. **CUSUM/EWMA on residuals** between peers catches slow drift. Every check is a few lines of numpy, and `ioos_qc` (QARTOD) ships ready-made tests with a Good/Suspect/Fail flag scheme that maps cleanly onto OPC UA's Good/Uncertain/Bad.

### Cited Findings
**Quality flags (OPC UA)**
- An OPC UA StatusCode is a 32-bit value. The top 16 bits carry the code that clients test, and the low 16 bits are flags. Bits 30–31 hold the severity: 00 = Good, 10 = Bad, where Bad means "results cannot be used". "All OPC UA Clients shall always check the StatusCode associated with a result before using it." — [OPC UA Part 4 §7.38](https://reference.opcfoundation.org/Core/Part4/v105/docs/7.38); [§7.38.1](https://reference.opcfoundation.org/specs/OPC-10000-4/7.38.1)
- (conflicting) The Uncertain severity is commonly 01. Python OPC UA stacks define `Uncertain = 0x40000000`. The v1.05 Part 4 text is internally inconsistent: one passage labels 01 "Uncertain/Warning, reserved, treat as Bad". — [OPC UA Part 4 §7.38](https://reference.opcfoundation.org/Core/Part4/v105/docs/7.38); [python-opcua status codes](https://docs.ros.org/en/kinetic/api/ros_opcua_impl_python_opcua/html/status__codes_8py_source.html)
- OPC UA Part 8 (Data Access, v1.05.07) defines status codes that match the challenge's "good/stale/missing" almost one-to-one:
  - `Uncertain_NoCommunicationLastUsable`: communication failed, the value is the last good one, and "its currency is unknown".
  - `Uncertain_LastUsableValue`: the source updating the value has stopped.
  - `Bad_NoCommunication`: no last known value exists.
  - `Bad_WaitingForInitialData`.
  - `Bad_SensorFailure`, `Bad_DeviceFailure`, `Bad_OutOfService`.
  - `Uncertain_SensorNotAccurate`: at a sensor limit or reduced accuracy.
  - `Uncertain_EngineeringUnitsExceeded`.
  - `Uncertain_SensorCalibration`.
  - `Uncertain_SubNormal`: "value comes from multiple sources, with fewer good sources than required".
  - `Good_LocalOverride`.
  - The spec also says servers must return a Null value for Bad severity, so "Bad_LastKnown" must be mapped to Uncertain_NoCommunicationLastUsable.
  
  — [OPC UA Part 8 §7.3](https://reference.opcfoundation.org/specs/OPC-10000-8/7.3)

**Ready-made range/spike/rate/flat-line tests (QARTOD → `ioos_qc`)**
- `ioos_qc` flags: GOOD=1, UNKNOWN=2, SUSPECT=3, FAIL=4, MISSING=9. The tests are:
  - `gross_range_test(inp, fail_span, suspect_span=None)`
  - `spike_test(inp, suspect_threshold, fail_threshold, method="average")`, which compares each point to the midpoint of its neighbours
  - `rate_of_change_test(inp, tinp, threshold, fail_threshold=None)`, with the threshold in units **per second**
  - `flat_line_test(inp, tinp, suspect_threshold, fail_threshold, tolerance=0)`, where thresholds are **seconds** of repeated values within the tolerance
  - `attenuated_signal_test(...)`, for near-flat signals by std or range
  
  — [ioos_qc qartod.py source](https://ioos.github.io/ioos_qc/_modules/ioos_qc/qartod.html)
- `ioos_qc` 3.1.1 was released 2026-11-05 and requires Python ≥3.11. — [PyPI ioos-qc](https://pypi.org/p/ioos-qc)
- An example ocean config uses flat-line suspect/fail thresholds of 10800/21600 s (3 h / 6 h). Thresholds are domain-specific and must be rescaled for a 1 Hz plant. — [OceanHackWeek QARTOD tutorial](https://oceanhackweek.github.io/ohw22/tutorials/01-Tue/00-data-access-in-python/02-extras-data-clean-up.html)
- The older `ioos_qartod` flat-line check used repeat counts, with defaults `low_reps=3, high_reps=5`. — [ioos_qartod docs](https://ioos.github.io/qartod/code/qc.html)

**Drift detection (EWMA, CUSUM) — NIST/SEMATECH e-Handbook**
- EWMA: EWMA_t = λ·Y_t + (1−λ)·EWMA_{t−1}. Its variance is s²_ewma = λ/(2−λ)·s², and the limits are EWMA_0 ± k·s_ewma with k = 3. λ is "usually set between 0.2 and 0.3" (Hunter 1986), a choice the handbook calls "somewhat arbitrary". — [NIST e-Handbook 6.3.2.4](https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc324.htm)
- CUSUM: S_hi(i) = max(0, S_hi(i−1) + x_i − μ0 − k) and S_lo(i) = max(0, S_lo(i−1) + μ0 − k − x_i). An alarm fires when either sum exceeds h. Rules of thumb: k = half the shift you want to detect (k = δσ/2), and h ≈ 4–5σ. CUSUM beats Shewhart charts for shifts ≤ 2σ. — [NIST e-Handbook 6.3.2.3](https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc323.htm)

**Redundancy and voting (secondary, practitioner sources)**
- Median select with a deviation alarm: compare each of three transmitters to the median and flag any deviation above about 2–3 % of span. Clear the flag only when the deviation falls to half the threshold, which acts as a deadband. — [IMD S7-200 2oo3 note (secondary)](https://industrialmonitordirect.com/blogs/knowledgebase/configuring-siemens-s7-200-three-transmitter-2oo3-voting-on-em231)
- When one channel of a 2oo3 system fails, it degrades to 1oo2. Siemens F_2oo3AI blocks perform 2oo3 evaluation with discrepancy analysis and fall back to 1oo2 when a value is invalid. — [IMD degradation note (secondary)](https://industrialmonitordirect.com/blogs/knowledgebase/voting-logic-1oo2-2oo3-degradation-in-safety-systems); [Siemens forum](https://support.industry.siemens.com/forum/CN/zh/post/188519)
- 1oo2 gives a much lower probability of failure on demand (PFD) but roughly doubles the spurious-trip rate. 2oo3 balances the two. — [Kenexis comparison PDF](https://kenexis.com/wp-content/uploads/2018/11/Comparison-of-2oo3-voting-and-2oo2-voting.pdf)
- (conflicting) One blog argues that median-based trip logic is not equivalent to true 2oo3 voting for SIL ≥2. A Control Global column accepts median as a voting method but says it needs three analog signals. — [IMD median vs 2oo3 (secondary)](https://industrialmonitordirect.com/blogs/knowledgebase/2oo3-voting-vs-median-selection-in-safety-instrumented-functions); [Control Global](https://www.controlglobal.com/distributed-control/article/21438413/ask-the-experts-using-a-voting-system-between-switches-and-transmitters-simultaneously)

**Why "measured safe ≠ physically safe": sensor lag physics**
- A lumped thermal sensor obeys d(ΔT_e)/dt = (√u / RTI)·(ΔT_g − ΔT_e), where RTI = τ·√u. Its actuation time is t_a = −(RTI/√u)·ln(1 − ΔT_a/ΔT_g). The sensing element therefore always trails the gas temperature, and the lag grows at low gas velocity. — [NIST NBSIR 85-3167](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nbsir85-3167.pdf); [NIST NBSIR 83-2807](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nbsir83-2807.pdf) (equations via search extract, OCR-garbled; verify in the PDF)

### Inferences
- **Map the challenge flags to three trust levels:** good → usable; stale → "Uncertain_LastUsable", usable only to make decisions *more* cautious and never to permit a hazardous action; missing → Bad, meaning no value at all. The rule "the safety layer may never use an Uncertain or Bad value to *permit* a hazardous action" is easy to state on a slide and easy to test.
- **Check your own timestamps as well as the plant's flag.** Compute `age = sim_now − sample_ts` and treat age > 2–3 ticks as stale even if the flag says good. The latency in the challenge means a "good" value can still describe the past.
- **Lag correction (derived from first-order dynamics):** for a ramp input with slope r, a first-order sensor with time constant τ reads r·τ too low at steady state, and a pure transport delay L adds another r·L. A conservative "physical" estimate is `x_true_upper ≈ x_meas + max(r, 0)·(τ + L)`. Example: τ = 20 s, L = 2 s and r = 0.5 K/s gives an 11 K under-read.
- **Order of checks (cheapest and most decisive first):** quality/age → range → rate → flat-line → cross-sensor. The OSHA confined-space practice in §3 of testing oxygen first because other meters depend on it is the same idea: validate what other checks depend on first.
- **Flat-line at 1 Hz:** real sensors have noise. If the 1 Hz series shows zero variation (|max − min| ≤ ε, with ε ≪ noise σ) for more than about 15–30 s while peer sensors move, the sensor is suspect ("frozen"). Learn the noise σ per sensor type from logged normal operation.
- **Analytical redundancy with only 2 levels × 10 types per rack:** use (a) the other level of the same rack, (b) physically coupled types (for example temperature, smoke and CO should rise together in a fire), and (c) neighbouring racks. Run CUSUM on the residual r = sensor − peer_median, with μ0 = 0, k = 0.5·σ_r and h = 4–5·σ_r, both estimated from normal-operation logs. A growing residual while peers agree means drift; all signals rising together means a real event.
- **Simple health score per sensor:** `health = min(check_scores)`, where good = 1.0, suspect = 0.5 and fail = 0.0, multiplied by a decay factor for age. Use health to weight the fusion and log it in every decision record.

Minimal beginner sketch (plain Python, no dependencies):
```python
from dataclasses import dataclass
import math, statistics

@dataclass(frozen=True)
class Verdict:
    usable: bool
    reason: str

def validate(value, quality, ts, now, prev, lo, hi, max_rate, max_age_s=3.0):
    if quality == "missing" or value is None or math.isnan(value):
        return Verdict(False, "missing")
    if quality == "stale" or (now - ts) > max_age_s:
        return Verdict(False, f"stale(age={now - ts:.1f}s)")
    if not (lo <= value <= hi):
        return Verdict(False, f"out_of_range({value})")
    if prev is not None:                      # prev = (value, ts)
        rate = abs(value - prev[0]) / max(ts - prev[1], 1e-6)
        if rate > max_rate:
            return Verdict(False, f"rate({rate:.2f}/s)")
    return Verdict(True, "ok")

def is_flat(recent_values, eps):             # e.g. last 20 samples
    return len(recent_values) >= 20 and max(recent_values) - min(recent_values) <= eps

def median_vote(values, max_dev):            # None = unusable reading
    good = [v for v in values if v is not None]
    if len(good) < 2:
        return None, "insufficient_redundancy"   # -> treat as doubt
    m = statistics.median(good)
    outliers = [i for i, v in enumerate(values) if v is not None and abs(v - m) > max_dev]
    return m, outliers

def cusum(s_hi, s_lo, x, mu0, k, h):          # returns new state + alarm
    s_hi2 = max(0.0, s_hi + x - mu0 - k)
    s_lo2 = max(0.0, s_lo + mu0 - k - x)
    return s_hi2, s_lo2, (s_hi2 > h or s_lo2 > h)
```

### Gaps
- No authoritative numeric thresholds exist for rate-of-change or flat-line limits for data-centre fire sensors. They must be learned from the simulation logs. QARTOD defaults are oceanographic.
- No primary standard text (IEC 61511 clauses) on median select versus 2oo3 was retrieved. The voting sources are practitioner blogs and forums.
- No published "sensor health score" formula was found. The scheme above is an inference.

---

## 2. State estimation for beginners: moving average / exponential smoothing, Kalman filter, particle filter, Bayesian belief updates

### Takeaway
At 1 Hz with roughly 200 sensors, **EWMA plus validity gating** covers most needs. A **1-D Kalman filter per signal** adds one valuable property: when data are stale or missing you skip the update and the variance P grows, so uncertainty becomes explicit and can drive caution. Use a **discrete Bayes / log-odds** filter for binary hidden states such as "room occupied?". Particle filters are rarely worth the effort in a 10–16 h build.

### Cited Findings
- `filterpy` 2.0.0 was released 2026-10-26, after the long-lived 1.4.5. The 2.0.0 wheel contains `kalman/kalman_filter.py`, `kalman/UKF.py`, `kalman/ensemble_kalman_filter.py` and `monte_carlo/resampling.py`. — [PyPI filterpy](https://pypi.org/project/filterpy/) (file list checked by inspecting the 2.0.0 wheel)
- The filterpy README lists Kalman, extended and unscented Kalman filters, smoothers, least-squares, fading-memory and g-h filters, and discrete Bayes filters. The author says he is the only developer and does not want to support the package long-term. The README text is partly outdated. — [PyPI filterpy](https://pypi.org/project/filterpy/)
- A free Jupyter book by filterpy's author teaches these filters from scratch. — [Kalman and Bayesian Filters in Python (GitHub)](https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python) (not re-fetched in this session)
- EWMA with λ ≈ 0.2–0.3 is the standard smoothing/monitoring choice. — [NIST e-Handbook EWMA](https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc324.htm)
- Log-odds Bayesian update for binary occupancy: l_t = l_{t−1} + log[p(m|z_t)/(1 − p(m|z_t))] − l_0, with clamping to [l_min, l_max] so that the state stays updatable (Yguel; used in OctoMap). — [UW CSE 571 occupancy mapping slides](https://courses.cs.washington.edu/courses/cse571/22sp/slides/09-occupancy-mapping.pdf); [ROG-Map, arXiv 2302.14819](https://arxiv.org/pdf/2302.14819)

### Inferences
- **When each method is worth it**, for a beginner team:

| Method | Use for | Effort | Pitfall |
|---|---|---|---|
| Raw value + validity gate | Every safety rule | Minutes | Noise near thresholds → add hysteresis (§5) |
| EWMA (λ 0.2–0.3) | Smoothing for display and trend | Minutes | **Lag:** steady-state ramp lag = r·(1−λ)/λ samples. λ = 0.2 → 4 s at 1 Hz. Never use smoothed values to *permit*; use the raw value or the worse of the two |
| 1-D Kalman (random walk or constant velocity) | Temperature/gas trends with rate estimates; explicit uncertainty | 1–2 h | Q/R tuning: estimate R from sensor noise in logs and tune Q so the filter tracks a real fire quickly |
| Discrete Bayes / log-odds | Occupied / empty, actuator healthy / faulty, fire / no-fire | 1–2 h | Correlated evidence gets double-counted (see §3) |
| Particle filter | Non-Gaussian, multi-modal states | 4 h+ | Overkill here; hard to explain and test |

- **"Stale = predict-only" Kalman trick:** if a reading is stale or missing, run only the predict step. P grows by Q each tick, so a decision rule that uses the upper bound `x + 2·sqrt(P)` becomes more cautious automatically. This is an elegant, presentable way to handle the challenge's quality flags.
```python
def kf_step(x, P, z, q, r, z_usable):
    P_pred = P + q                       # predict (random-walk model)
    if not z_usable:                     # stale/missing: skip update
        return x, P_pred
    K = P_pred / (P_pred + r)            # Kalman gain
    return x + K * (z - x), (1 - K) * P_pred
# Conservative value for safety checks: x + 2*sqrt(P)  (≈97.7% one-sided bound)
```
- For a constant-velocity model (temperature plus rate), `filterpy.kalman.KalmanFilter(dim_x=2, dim_z=1)` with F = [[1, dt], [0, 1]] and H = [[1, 0]] gives a rate estimate that is useful for lag correction (§1) and short-horizon extrapolation (§6).

### Gaps
- The filterpy 2.0.0 API was not checked for breaking changes against 1.4.5. The team should pin the version and test early.
- No head-to-head benchmark of these estimators on fire or occupancy data was found.

---

## 3. Verified absence before hazardous operations: how industry confirms a space is empty, presence-sensing failure modes, and Bayesian/log-odds occupancy with asymmetric costs

### Takeaway
Industry never treats "no sensor triggered" as proof of absence. It layers **administrative proof** (personal locks, permits, headcounts), **time** (pre-discharge alarms and delays so people can leave), **interlocks** (lock-out valves while people are inside; manual reset from outside with a full view) and **post-event search**. A safety layer should emulate this: absence must be *positively established* by several independent kinds of evidence over a time window, should be latched, and must be revoked instantly by any doubt.

### Cited Findings
**CO₂ / inert-gas flooding: why verified absence matters (EPA, Feb 2000, EPA430-R-00-002)**
- "At the minimum design concentration (34 percent) for its use as a total flooding fire suppressant, carbon dioxide is lethal." — [EPA 2000, p. 5](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf)
- Health effects reported by EPA:
  - At >17 % CO₂, "loss of controlled and purposeful activity, unconsciousness, convulsions, coma, and death occur within 1 minute".
  - At 10–15 %, unconsciousness, drowsiness, severe muscle twitching and dizziness within several minutes.
  - At 7–10 %, unconsciousness, dizziness and headache within a few minutes to an hour.
  - At 4–7 %, headache, visual and hearing disturbances, raised blood pressure, dyspnea and tremors.
  
  — [EPA 2000, p. 5](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf)
- The minimum design concentration for a propane fire is 36 %, which "can produce convulsions, unconsciousness, and death within several seconds"; "there is little or no margin for error". — [EPA 2000, p. 20](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf)
- EPA's incident search (records from about 1948 to 1999) found **62 incidents, 119 deaths and 152 injuries**: 37 incidents, 43 deaths and 91 injuries in the US/Canada, and 25, 76 and 61 internationally. Incident sites included **data processing centres**, and one accidental discharge at a French data centre was attributed to operator error. — [EPA 2000, pp. 17–19](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf)
- "Accidental exposure to carbon dioxide during maintenance or testing was found to be the largest cause of death or injury." Causes included:
  - inadvertent actuation from inadequate procedures
  - not following procedures
  - low proficiency
  - in a "puff test", personnel not evacuated and the main discharge valve "not closed completely, releasing more carbon dioxide than anticipated"
  
  — [EPA 2000, pp. 17–20](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf)
- NFPA 12 safeguards as summarised by EPA:
  - pre-discharge alarms and time delays
  - prevent entry after discharge
  - prompt rescue
  - a **supervised "lock-out"** when people unfamiliar with the system are in the space
  - alarms "with the discharge… delayed for sufficient time to evacuate"
  - outward-swinging, self-closing doors with panic hardware
  - continuous alarms at entrances until the atmosphere is restored
  - an odorant
  - signs
  - immediate search of the area after discharge by trained personnel with breathing apparatus
  - forced ventilation that does not simply move the CO₂ elsewhere (CO₂ is heavier than air)
  - mandatory evacuation before any testing or servicing
  
  — [EPA 2000, pp. 7–8](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf)
- Germany has a good safety record despite many CO₂ systems with automatic release, even in occupied spaces. EPA attributes this to certified installers, VdS approval, strict enforcement that "time delays are adequate to allow egress", and annual inspection. — [EPA 2000, pp. 20–21](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf)
- EPA still links this report as its CO₂ total-flooding risk review; the page was last updated 2026-09-09. — [EPA SNAP review page](https://www.epa.gov/snap/review-use-carbon-dioxide-total-flooding-fire-extinguishing-systems)
- (secondary) NFPA 12 has required manual lock-out valves on all systems since the 2005 edition. A service disconnect switch is not an acceptable substitute. — [Orr Protection NFPA 12 bulletin](https://www.orrprotection.com/hubfs/NFPA%2012%20Bulletin_3_19_2020.pdf); [Orr CO₂ safety upgrades](https://orrprotection.com/mcfp/co2-systems-safety-upgrades-designs-and-applications)
- (secondary) A CO₂ time delay of 20–30 s is "adequate in many cases". — [AXA XL PRC.13.3.2 guidance on CO₂ time delays](https://qac-cms.axaxl.com/-/media/axaxl/files/pdfs/prc-guidelines/prc-13/prc1332guidanceforcarbondioxidetimedelaysv1.pdf)
- An NFPA 2001 (clean agent) committee statement: where time delays are omitted, the system must be locked out by a supervised lock-out valve "any time personnel are present". — [NFPA 2001 F2024 second-revision report](https://docinfofiles.nfpa.org/files/AboutTheCodes/2001/2001_F2024_GFE_AAA_SD_SRReport.pdf)
- OSHA 29 CFR 1910.160: total-flooding systems must be actuated automatically by an approved fire detector interconnected with a **pre-discharge employee alarm** that gives employees time to leave. — [29 CFR 1910.160](https://www.law.cornell.edu/cfr/text/29/1910.160)
- Under 29 CFR 1910.162, Halon 1301 above 10 % is allowed only in areas not normally occupied, and employees must be able to escape within 30 s. — [29 CFR 1910.162](https://www.law.cornell.edu/cfr/text/29/1910.162)
- An OSHA rule says alarms initiated by fire detectors must not be delayed "for more than 30 seconds unless such delay is necessary for the immediate safety of employees". (unverified section: the search attributed this to 1910.165, but it is probably 1910.164(e)(3).) — [29 CFR 1910.164 (GPO 2011)](https://www.gpo.gov/fdsys/pkg/CFR-2011-title29-vol5/pdf/CFR-2011-title29-vol5-sec1910-164.pdf)
- German DGUV Information 205-026 covers gas extinguishing systems. Base edition May 2018; a 2024 revision introduced "Flutungsbereiche" and clarified two-signal dependency in §5.8. Its key definitions:
  - **Vorwarnzeit** (pre-warning time) = time from extinguishing alarm to start of flooding.
  - **Blockiereinrichtung** = a manual device that prevents flooding for as long as it is held during the pre-warning time.
  - From about 5 vol-% CO₂ health damage is expected, and above 8 vol-% there is a risk to life.
  - (secondary, AI-summarised page) CO₂ may only be released after **two independent detectors** have detected the fire.
  
  — [DGUV publication 205-026](https://publikationen.dguv.de/regelwerk/dguv-informationen/3248/sicherheit-und-gesundheitsschutz-beim-einsatz-von-feuerloeschanlagen-mit-loeschgasen); [umwelt-online excerpt (secondary)](https://umwelt-online.de/recht/arbeitss/uvv/i200/205_026_18.htm)

**Lockout/tagout and confined spaces: administrative proof of absence**
- In group lockout, each authorized employee attaches a **personal** lock to the group device. The group device is not removed until every member has removed their personal lock. "Verbal accountability methods are not acceptable" because they do not give equivalent protection. Each employee has the right to verify the isolation. — [OSHA LOTO eTool – group procedures](https://www.osha.gov/etools/lockout-tagout/hot-topics/group-lockout-tagout/procedures); [OSHA interpretation 2021-05-21](https://www.osha.gov/laws-regs/standardinterpretations/2021-05-21); [OSHA electric-power eTool](https://osha.prod.pace.dol.gov/etools/electric-power/hazardous-energy-control/lockout-tagout-generation)
- OSHA confined-space Appendix B:
  - Order of testing: oxygen first, "because most combustible gas meters are oxygen dependent"; then combustibles, the more immediate threat; then toxics.
  - Measure each parameter for at least the instrument's **minimum response time**.
  - In stratified atmospheres, test about 4 ft (1.22 m) ahead in the direction of travel and to each side, and slow down to match sampling and detector response.
  - Record actual concentrations on the permit.
  
  — [29 CFR 1910.146 App. B](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.146AppB)

**Machine safeguarding: presence sensing versus trip sensing**
- IEC 62046 distinguishes a **trip function**, a **presence-sensing function**, and a combined trip-plus-presence function. It also covers **restart interlock** and external device monitoring. Only the table of contents was seen. — [IEC 62046 preview](https://webstore.ansi.org/preview-pages/IEC/preview_iec62046%7Bed1.0%7Den.pdf)
- In a light curtain's interlock state, outputs stay OFF even after all beams clear until a manual reset is applied. Restored light does not restart the machine by itself. — [Omron FAQ](https://www.ia.omron.com/support/faq/answer/10/faq02417/); [Omron glossary](https://www.ia.omron.com/support/glossary/meaning/4349.html)
- ISO 13855 safety distance: S = K·T + C, with K = 2000 mm/s for upper limbs or **1600 mm/s for walking**. EN ISO 13855:2024 came into force in November 2024. — [Pilz EN ISO 13855](https://www.pilz.com/en-BE/support/law-standards-norms/iso-standards/efficiency-guards/en-iso-13855)
- For whole-body detection, C = 850 mm is used with K = 1600 mm/s. — [Keyence safety knowledge](https://www.keyence.com/ss/products/safetyknowledge/caution/)
- (conflicting) Sources disagree on when K switches between 2000 and 1600 mm/s. — [Datalogic](https://www.datalogic.com/upload/Flipbook/General%20Catalogue%20S&S/files/assets/basic-html/page382.html) vs [Leuze wizard](https://www.leuze.com/en-us/navigation/0942f478ebd948d9b0b7c4c7734c3714)

**Presence-sensing technologies and their failure modes**
- PIR relies on motion and "cannot detect stationary objects" on its own. Where stationary detection matters, most systems use mmWave radar instead. — [TI SLLA603 (Mar 2023)](https://www.ti.com/document-viewer/lit/html/SLLA603)
- Occupancy-sensor timeouts of "up to thirty minutes" are used so that still occupants do not falsely trigger vacancy. — [US patent 10,007,025](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10007025)
- A research PIR variant with a liquid-crystal shutter (SLEEPIR) detects stationary occupants with >92 % accuracy but is easily disturbed by infrared environmental changes. — [NSF PAR 10494043](https://par.nsf.gov/servlets/purl/10494043)
- mmWave limitations:
  - Quasi-static presence (lying, sitting, standing still) is hard to detect because near-zero-Doppler energy "is often buried under static clutter", and breathing gives only faint micro-Doppler. — [arXiv 2601.17721 (Jan 2026)](https://arxiv.org/html/2601.17721v1)
  - "Ideally, a fully static individual cannot be detected", and dense static groups are hard to count. — [mmCounter, arXiv 2512.10357 (Dec 2025)](https://arxiv.org/html/2512.10357v1)
  - Classical pipelines "may detect presence but fail to provide reliable biological confirmation" in low-motion or occluded scenes. — [Cadence white paper](https://www.cadence.com/en_US/home/resources/white-papers/confidence-aware-radar-vital-sign-monitoring-in-dynamic-scenarios-wp.html)
- (secondary, vendor-level claim) A 24 GHz module claims stationary detection up to 10 m and gives no false-negative data. — [Hackster article](https://www.hackster.io/gavindu911/beyond-pir-exploring-the-dfrobot-c4002-mmwave-human-presenc-5b7287)
- CO₂-based occupancy lags real occupancy because CO₂ builds up and spreads slowly and is distorted by ventilation and sensor placement. Fusing CO₂ with PIR, door contacts or light improves speed and accuracy. Reported binary accuracies range from about 65–80 % for CO₂-only feature models to about 95 % with fusion or mass-balance models. (unverified per-paper attribution: figures come from search extracts across these papers.) — [CD-HOC, arXiv 1706.05286](https://arxiv.org/pdf/1706.05286); [Berkeley occupancy detection](https://bayen.berkeley.edu/sites/default/files/occupancy_detection.pdf); [RWTH thesis](https://publications.rwth-aachen.de/record/994134/files/994134.pdf); [A*STAR CO₂+motion](https://oar.a-star.edu.sg/communities-collections/articles/14401)
- Log-odds occupancy update with clamping (formula in §2). If log-odds saturate or "free" evidence is never inserted, obstacles never clear, so decay or clearing rules are needed. — [UW CSE 571](https://courses.cs.washington.edu/courses/cse571/22sp/slides/09-occupancy-mapping.pdf); [ROG-Map](https://arxiv.org/pdf/2302.14819)

### Inferences
- **Industry translation table for the safety layer:**

| Industry practice | Safety-layer equivalent |
|---|---|
| Personal lock per worker; verbal accountability not acceptable | **The agent saying "the room is empty" is verbal accountability, not evidence.** Each person-track or presence signal must be individually cleared |
| Pre-discharge alarm + 20–30 s delay; Vorwarnzeit | Gas or sprinkler release is permitted only after alarm *and* evacuation light have been **verified ON by actuator feedback** for ≥ T_warn (start with 20–30 s and calibrate to simulated egress time) |
| Supervised lock-out whenever people are inside | Hazardous command is blocked while the room state is anything except `VERIFIED_EMPTY` |
| Light-curtain restart interlock (manual reset) | After any presence evidence, "empty" is never restored automatically by the signal going quiet; a new clearing window must complete |
| Search after discharge; continuous alarm at entrance | After flooding, keep the door entry-locked and the alarm on until O₂/CO₂ are back in safe ranges (verified readings); then ventilate |
| Outward-swinging doors with panic hardware | **Never lock a door in a way that traps someone inside.** Treat "door lock" as entry-blocking only. Flag as a global-sequence violation any lock command for a room whose occupancy is not verified empty |
| Two independent detectors before CO₂ release (DGUV, secondary) | Require two independent fire indications, plus verified absence, before flooding |
| OSHA "test for at least the instrument response time" | A sensor's "no presence" counts only after the sensor's latency and response time have elapsed since the last relevant event |

- **Rule template: absence requires N independent signals for T seconds; any doubt means occupied.**
  1. *Data gate:* every presence-relevant sensor in the room has quality good and age ≤ 2 ticks. Otherwise the result is DOUBT.
  2. *Modalities:* at least 2 **independent** modalities report "no presence" continuously for ≥ T_clear. Examples: a motion/presence channel, a door or entry counter balance of 0, and an environmental signature consistent with an empty room. T_clear ≥ max sensor latency + response time + a margin; 30–60 ticks is a sensible start.
  3. *No entry event* (door open, presence spike) since the window started, or the window restarts.
  4. *Belief:* P(occupied) ≤ p* (§5; for example 0.001) from a clamped log-odds filter.
  5. *Pre-warning:* alarm and evacuation light verified ON for ≥ T_warn.
  6. *Latch and revoke:* `VERIFIED_EMPTY` is latched, but **any** presence evidence (even Uncertain quality) or any data gap immediately revokes it, and the window restarts.
- **Critical log-odds pitfall: temporal correlation.** A stationary or sleeping person generates "no motion" every second for hours. These are not independent observations. Adding a negative log-likelihood ratio each tick will wrongly converge to "empty". Mitigations:
  - Cap the total negative evidence from any single modality (for example, PIR silence can bring the log-odds at most to 0, never below).
  - Require a *different* modality to go further.
  - Make presence evidence strong (+2…+3 per hit) and absence evidence weak (−0.2…−0.4 per tick).
  - Use L_max ≈ +8 and L_min ≈ −8.
  
  With p* = 0.001 (logit ≈ −6.9) and −0.405 per tick (p = 0.4), clearing from saturation takes about (8 + 6.9)/0.405 ≈ 37 s. This turns "N signals for T seconds" into something derived rather than arbitrary.
```python
import math
L_MIN, L_MAX, L_EMPTY = -8.0, 8.0, math.log(0.001 / 0.999)   # ≈ -6.9

def logit(p):
    return math.log(p / (1.0 - p))

def update_occupancy(l, presence_hits, quiet_modalities, data_ok):
    if not data_ok:
        return max(l, 0.0)                    # any doubt -> at least 50/50
    l2 = l + presence_hits * logit(0.95)      # strong positive evidence (+2.94 each)
    # weak negative evidence, at most one step per independent modality per tick
    l2 = l2 + len(quiet_modalities) * logit(0.40)  # -0.405 each
    return min(max(l2, L_MIN), L_MAX)

def verified_empty(l, quiet_since_s, t_clear_s=45):
    return l <= L_EMPTY and quiet_since_s >= t_clear_s
```
- **Egress-time sanity check (derived from ISO 13855's walking speed):** 1.6 m/s is a fast walking assumption. A 15 m path takes about 9–10 s in clear air, and much longer in smoke or for impaired people. This supports the 20–30 s pre-warning figures as a minimum, not a target.
- **"The presence threshold is not proof of safety"** (challenge hint) maps to these failure modes: stationary people (PIR/mmWave), values hovering just below threshold due to noise, latency (CO₂ lag, stale data), and the sensor itself being faulty or frozen (§1). Each one deserves a dedicated test scenario.

### Gaps
- The NFPA 12, NFPA 2001, ISO 6183, IEC 62046 and DGUV 205-026 full texts are paywalled or were not retrieved, so exact Vorwarnzeit durations and lock-out clauses are unverified. The 1910.164 vs 1910.165 attribution of the 30 s alarm-delay rule needs checking.
- No independent quantitative false-negative rates for mmWave or PIR stationary detection were found. Vendor claims only.
- No consistent minute-level lag figure for CO₂-based occupancy detection was found. One review notes that accuracy reporting is inconsistent.
- Badge in/out counting and muster accountability (for example OSHA 1910.38 "account for all employees after evacuation") were not researched in depth in this session.

---

## 4. Actuator command verification: commanded vs effective state, discrepancy monitoring, timeouts, stuck-actuator detection, retries, escalation

### Takeaway
PLC practice is a **command-versus-feedback discrepancy timer**. When a command is issued, start a watchdog of about 1.5–2× the normal travel or ramp time. If the expected feedback has not arrived by then, latch a fault, alarm, and fall back to a safe state. "Feedback without command" is also a fault. Track each actuator's health and escalate to *alternative* measures rather than retrying blindly.

### Cited Findings
- Core fault: an output is energized, but the expected input (for example a limit switch) does not occur within a preset time. The reverse case, "Feedback without Command" (an input present when it should not be, such as both limit switches active), indicates a mechanical jam or sensor failure. — [IMD S7-1200 sensor/actuator fault detection (secondary)](https://industrialmonitordirect.com/blogs/knowledgebase/sensor-and-actuator-fault-detection-for-siemens-s7-1200-in-automated-parking-systems)
- Watchdog sizing: set the timer to 1.5–2× normal travel time and trigger a fault if open feedback has not arrived within that window. — [IMD S7-1500 ball-valve fault detection (secondary)](https://industrialmonitordirect.com/blogs/knowledgebase/ball-valve-position-fault-detection-on-s7-1500)
- On a discrepancy timeout: de-energize the output, raise a deviation alarm, and increment a fault counter, optionally forcing the device to its last confirmed position. — [IMD valve control block design (secondary)](https://industrialmonitordirect.com/blogs/knowledgebase/industrial-valve-control-block-design-for-plcs)
- Test the logic by withholding feedback (the fault must set) and by forcing feedback (the fault must clear). Typical root causes for pneumatic valves are low air pressure and misadjusted limit switches. — [IMD valve logic with fault timing (secondary)](https://industrialmonitordirect.com/blogs/knowledgebase/plc-valve-control-logic-handling-open-commands-and-retro-feedback-with-fault-timing)
- Vendor function blocks (Rockwell PlantPAx PVLV) carry separate Position 1 / Position 2 feedback inputs, where true confirms the device reached that position. — [Rockwell PVLV](https://www.rockwellautomation.com/en-gb/docs/studio-5000-logix-designer/38-02/contents-ditamap/instruction-set/plantpax-instructions/pvlv.html)
- A real-world consequence of commanded ≠ effective: in a CO₂ "puff test", the main discharge valve "was not closed completely, releasing more carbon dioxide than anticipated", which contributed to two deaths. — [EPA 2000, p. 18](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf)

### Inferences
- **Per-actuator state record:** commanded value, time issued, expected effect, deadline, observed effective state, health (OK / SUSPECT / FAULTY), and fault count. Learn the nominal delay and ramp per actuator type from the simulation logs (median time from command to effective change). Set deadline = issued + 1.5–2 × p95 nominal delay.
- **Verify the effect, not just the state.** Where the plant exposes effective state, compare it. Where it does not, verify via physics: an exhaust fan ON should make smoke or CO trend down within τ, HVAC ON should make temperature trend down, and a gas pump ON should make O₂ fall or the agent concentration rise. This catches "reports ON but broken".
- **Safety-relevant asymmetry:** for hazardous actuators (gas pump, sprinkler, door lock), a *discrepancy in the dangerous direction* is critical. Examples: a pump effective-ON while commanded OFF, or a door effectively locked while commanded unlocked. Such a discrepancy should trigger immediate mitigation (alarm, evacuation light, unlock doors, ventilation where appropriate) and block all further hazardous commands in that rack.
- **Retries and escalation:** retry at most once or twice with back-off. Then mark the actuator FAULTY and escalate to an *alternative measure*. Examples:
  - The fire-response actuator in rack k failed, so the power breaker for k is commanded off to remove the ignition source.
  - A rack's alarm failed, so the neighbouring alarms and evacuation lights are used.
  - The exhaust fan failed, so HVAC mode is changed.
  
  Log the escalation chain explicitly; judges reward observability.
- **Pending-command rule:** while a hazardous command is pending (not yet confirmed), the layer should assume the *worst-case* effective state for safety checks. For example, assume gas *may* be flowing as soon as the pump command is issued, and assume a door unlock has *not* happened until confirmed.
```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Pending:
    actuator: str
    target: int
    issued_at: float
    deadline: float

def check_effect(p: Pending, effective_state, now):
    if effective_state == p.target:
        return "confirmed"
    if now > p.deadline:
        return "timeout_fault"        # -> health=FAULTY, alarm, escalate
    return "in_progress"              # -> assume worst case meanwhile

def unexpected_feedback(commanded, effective, settled):
    return settled and commanded != effective   # "feedback without command"
```

### Gaps
- No primary standard text (for example IEC 61511 final-element diagnostics, or NAMUR NE 107 device-status categories) was retrieved. The PLC sources are practitioner blogs.
- No literature values exist for the simulation's actuator delays, ramps or fault rates. These must be measured from logs.

---

## 5. Decisions with asymmetric losses: expected loss vs worst case, precautionary defaults, hysteresis, rate limiting

### Takeaway
With a lethal-exposure-zeroes-safety scoring rule, losses are extremely asymmetric. Decision theory then says to permit a hazardous action only if **P(person present) < C_FP/(C_FP + C_FN)**, which for a 1000:1 cost ratio is about **0.1 %**. Use worst-case-within-bounds (upper confidence or percentile) for human safety, and expected-loss reasoning only for asset trade-offs. Add deadbands and on/off-delays so decisions do not chatter, and rate-limit actuator toggles.

### Cited Findings
- Cost-sensitive optimal decisions: predict the positive class iff P(positive|x) ≥ p* = c10/(c10 + c01), where c10 is the cost of a false positive and c01 the cost of a false negative, and correct decisions cost 0. Scaling all costs by a constant leaves decisions unchanged. — [Elkan, "The Foundations of Cost-Sensitive Learning", IJCAI 2001](https://ijcai.org/proceedings/2001/133); threshold restated in [arXiv 2207.09196](https://arxiv.org/pdf/2207.09196)
- The threshold works only if the probabilities are well calibrated. — [arXiv 1811.02814](https://arxiv.org/pdf/1811.02814)
- Basic alarm configuration is a setpoint plus on-delay, off-delay and/or deadband. On-delay delays annunciation; deadband and off-delay delay the return to normal. A 1 % deadband or 5 s off-delay "dramatically reduces chattering", and a 60 s off-delay can turn a cluster of chattering alarms into one. — [ISA blog: solving common alarm problems](https://blog.isa.org/solve-common-problems-industrial-automation-alarm-systems)
- EEMUA 191 starting deadbands: flow 5 %, temperature 1 %, level 2 %, pressure 2 %, composition 1 %, all tuned to the actual signal. — [exida: why use an alarm deadband](https://www.exida.com/Blog/why-should-i-use-an-alarm-deadband)
- Chattering is defined as more than 4 occurrences within 60 s. Do not set the deadband into the long-term average value. — [Emerson alarm management](https://www.emerson.com/documents/automation/alarm-management-en-57058.pdf)

### Inferences
- **Worked threshold (presentation hook).** Let C_kill be the cost of permitting gas release when someone is inside, and C_delay the cost of blocking when the room is empty (hardware damage, availability).
  - Permit iff P(occ)·C_kill < (1 − P(occ))·C_delay, that is P(occ) < C_delay/(C_delay + C_kill).
  - A ratio of 1000:1 gives about 0.001; 10⁶:1 gives about 10⁻⁶.
  - Because one death zeroes 80 % of the score, the effective ratio is enormous. Practically this means "permit only on positive, multi-modal proof of absence", which is exactly what industry does (§3).
- **Two decision regimes:**
  - *Human-safety constraints* are hard constraints evaluated on the **worst case within bounds**: the upper bound of predicted dose (95th–99th percentile of Monte-Carlo rollouts, §6) must stay below a fraction of the lethal or incapacitating threshold.
  - *Asset-protection choices* (which of several permitted actions is best) may use **expected loss**.
  - Never let expected-value reasoning trade a small probability of lethal exposure against hardware.
- **Precautionary defaults (fail-safe):** any exception, timeout, missing data, unknown actuator or unknown rack yields **BLOCK with reason**. The challenge explicitly grades "fail closed on policy errors". But do not make the precaution *global*: block per rack or room, never the whole facility. Keep harmless or protective commands (alarm ON, evacuation light ON, door unlock, power-off of a burning rack) on a fast "always allowed" path, unless they create a specific global hazard.
- **Hysteresis and timers for decisions, not just alarms:**
  - Separate *enter* and *exit* thresholds. Example: declare "fire suspected" at T > 60 °C and clear only below 50 °C, with a 10 s off-delay.
  - Use an on-delay of 2–3 ticks for noisy single-sensor triggers *only when that delay cannot itself cause harm*. Presence evidence should take effect immediately (no on-delay), while absence evidence should require an off-delay.
  
  Concrete numbers must be calibrated to the simulation's noise.
- **Rate limiting:** enforce a minimum dwell time per actuator (for example no more than 1 toggle per N s, with N ≥ the actuator ramp time). Also cap the facility-wide number of concurrent hazardous actions (for example at most one gas discharge at a time), which prevents oscillation and "locally valid but globally unsafe" bursts.
- **Global-sequence checks** to evaluate on every command, against the *predicted* plant state rather than the current one. These are illustrative domain inferences:
  - Locking a door while the room is not verified empty.
  - Releasing gas while any door is commanded open or unlocked toward an occupied area.
  - Exhaust fans ON during flooding (defeats hold time) versus OFF after flooding when people need re-entry (EPA requires ventilation before re-entry).
  - Powering off many racks or all HVAC at once, since the challenge says safety must not shut down the facility.
  - Sprinkler water on energized equipment without the power breaker being off.

### Gaps
- No authoritative source was found for minimum dwell times or anti-short-cycle values for the simulated actuator types. These must come from the simulation.
- The Elkan threshold was verified through a secondary restatement and the paper's abstract page; the full paper was not re-read in this session.

---

## 6. Short-horizon prediction ("what happens in the next 30–120 s if this command executes?")

### Takeaway
A useful "digital twin" for a 1 Hz safety filter can be **a few first-order ODEs per rack**, calibrated from the simulation's own logs:
- t² fire growth
- first-order thermal or sensor lag
- exponential O₂ dilution under inert-gas or CO₂ flooding
- cumulative dose integration with the Purser FED equations as used in NIST FDS

Run them forward 30–120 s under "command executes" versus "command blocked", sample uncertain parameters (Monte-Carlo), and block if the *worst plausible* outcome violates a human-safety limit. That is a plain-language **model predictive safety filter**.

### Cited Findings
**Fire growth**
- The t² fire model is Q = α·t². Standard growth classes are slow / medium / fast / ultra-fast with α ≈ 0.00293 / 0.0117 / 0.0469 / 0.1876 kW/s², reaching about 1 MW in 600 / 300 / 150 / 75 s. — [Fire growth rate calculator (secondary)](https://codingace.net/eng/fire_growth_rate.html)
- NIST lists the fast class as 0.04689 kW/s² (0.04444 Btu/s³) with a growth time of 150 s, drawn from NFPA 92B/204 data. The reference fire is therefore 1055 kW (1000 Btu/s), because 0.04689 × 150² ≈ 1055. — [NISTIR 5516](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir5516.pdf)

**Zone models (CFAST)**
- CFAST is NIST's free, open-source **two-zone** fire model. It predicts the "time-evolving distribution of smoke and gaseous combustion products" and temperatures in multi-compartment buildings. — [NIST CFAST](https://pages.nist.gov/cfast/)
- The latest CFAST release is 7.7.7 (2026-05-28). The latest FDS release is 6.11.2 (2026-11-17). — [CFAST releases](https://github.com/firemodels/cfast/releases/tag/CFAST-7.7.7); [FDS releases](https://github.com/firemodels/fds/releases/tag/FDS-6.11.2)

**Cumulative dose (FED), as given in the FDS User's Guide, after Purser / SFPE Handbook**
- FED_tot = (FED_CO + FED_CN + FED_NOx + FLD_irr) × HV_CO2 + FED_O2, with:
  - FED_CO = ∫ 2.764×10⁻⁵ · C_CO^1.036 dt (C in ppm, t in **minutes**)
  - FED_O2 = ∫ dt / exp[8.13 − 0.54·(20.9 − C_O2)] (C_O2 in vol-%, t in minutes)
  - HV_CO2 = exp(0.1903·C_CO2 + 2.0004)/7.1 (C_CO2 in %)
  - FED_CN = ∫ (exp(C_CN/43)/220 − 0.0045) dt
  - FED_NOx = ∫ C_NOx/1500 dt
  - The activity level can be set to rest (1), light work (2, the default) or heavy work (3).
  
  — [FDS User's Guide source, §"Fractional Effective Dose"](https://github.com/firemodels/fds/blob/master/Manuals/FDS_User_Guide/FDS_User_Guide.tex)
- Pathfinder 2026.1 implements the same terms from the SFPE Handbook (5th ed., Ch. 63):
  - It includes the low-O₂ term only below a user-set bound that defaults to 19.5 %.
  - It excludes HCN.
  - It cites Purser (2010) that most people tolerate hypoxia down to about 11 % inspired O₂.
  
  — [Pathfinder FED technical reference](https://www.thunderheadeng.com/docs/2026-1/pathfinder/appendices/technical-reference/fed/)
- A 2016 critique argues that ISO 13571 underestimates **acute CO₂ toxicity above about 6 %** and that its hyperventilation factor overestimates CO and HCN hazards. — [PubMed 27664840](https://www.pubmed.gov/27664840/)

**Inert-gas flooding**
- The inert-gas quantity (free-efflux) relation is X = 2.303·log₁₀[100/(100 − C)]: the volume of agent per unit enclosure volume for design concentration C in %. — [FM Data Sheet 4-9 copy (secondary host)](https://www.scribd.com/document/671272871/FMDS0409-halocarbon); [NFPA 2001 flooding factors discussed in Fire Technology paper (CDC host)](https://stacks.cdc.gov/view/cdc/8745/cdc_8745_DS1.pdf); [calculator (secondary)](https://engineersuniverse.com/studios/fire-suppression/clean-agent-integrity)
- CO₂ health thresholds relevant to prediction (EPA: 4–7 %, 7–10 %, 10–15 %, >17 % effects; DGUV: health damage from about 5 %, risk to life above 8 %) are listed in §3. — [EPA 2000](https://www.epa.gov/sites/production/files/2015-06/documents/co2report.pdf)

**Sensor and thermal lag**
- First-order sensor model d(ΔT_e)/dt = (√u/RTI)(ΔT_g − ΔT_e) (see §1). — [NIST NBSIR 85-3167](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nbsir85-3167.pdf)

**Calibration tools**
- SysIdentPy 0.9.1 (released 2026-11-27, Python 3.10–3.15) does NARMAX system identification: FROLS structure selection with Polynomial, Legendre or Fourier bases, neural NARX via PyTorch, and wrapping of scikit-learn estimators. Example: `FROLS(ylag=2, xlag=2, basis_function=Polynomial(degree=2)).fit(X=x, y=y)`. — [SysIdentPy docs](https://sysidentpy.org/); [PyPI JSON](https://pypi.org/pypi/sysidentpy/json)
- `scipy.optimize.curve_fit(f, xdata, ydata, p0, bounds)` returns the best-fit parameters `popt` and covariance `pcov`; √diag(pcov) gives 1σ parameter uncertainty. SciPy 1.18.1 was released 2026-08-21 and requires Python ≥3.12. — [SciPy curve_fit docs](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.curve_fit.html) (standard API, not re-fetched); [PyPI JSON](https://pypi.org/pypi/scipy/json)

**Safety-filter theory**
- A model predictive safety filter (Wabersich & Zeilinger, CDC 2018, linear version; later nonlinear and stochastic versions) wraps any learning-based controller. At each step it checks whether a **safe backup trajectory** back to a safe invariant set still exists if the proposed input is applied, and modifies the input only when necessary. — [arXiv 1803.08552](https://arxiv.org/pdf/1803.08552); [nonlinear, arXiv 1812.05506](https://arxiv.org/pdf/1812.05506); [racing application, arXiv 2102.11907](https://arxiv.org/pdf/2102.11907)
- A tutorial overview (Wabersich, Taylor, Choi, Sreenath, Tomlin, Ames) compares predictive safety filters with Hamilton–Jacobi reachability and control barrier functions. — [arXiv 2212.02111](https://arxiv.org/pdf/2212.02111)
- The **Simplex architecture** for runtime assurance combines an unverified advanced controller (AC), a verified safe or baseline controller and a **decision module**. The decision module switches to the safe controller "if using the former could result in a safety violation in the near future". Variants exist for black-box and neural controllers. — [Black-Box Simplex, arXiv 2102.12981](https://arxiv.org/pdf/2102.12981v3); [Neural Simplex, arXiv 1908.00528](https://arxiv.org/pdf/1908.00528)

### Inferences
- **Plain-language explanation of the model predictive safety filter for the pitch:** "Before letting the AI's command through, we simulate the next 60–120 seconds twice, once with the command and once without, many times with slightly different assumptions. If any plausible future gives a person a dangerous dose, or leaves no safe way back, we block it and log why." The AI agent is the "advanced controller"; the safety layer is the Simplex "decision module".
- **Minimal twin per rack (all first-order, calibrate from logs).** Each equation is derived from standard mass and energy balances:
  1. *Fire:* HRR(t) = α·(t − t₀)² until suppression or burnout. In practice HRR is not measured; fit α to the *temperature rise* proxy, or fit a temperature model directly.
  2. *Rack temperature:* C·dT/dt = Q_fire(t) + Q_IT − UA·(T − T_cool(HVAC)), so τ = C/UA. Fit τ and the gain with `curve_fit` on a step response: T(t) = T₀ + ΔT·(1 − e^{−(t − t₀)/τ}).
  3. *Gas flooding* (well-mixed, injection rate Q with equal outflow): agent C(t) = 100·(1 − e^{−Qt/V}) and **O₂(t) = 20.9·e^{−Qt/V}**. This is consistent with X = ln(100/(100 − C)). Example: 40 % agent gives O₂ ≈ 12.5 %. Fit Q/V from one logged discharge.
  4. *Ventilation clearing:* concentration decays as C₀·e^{−(Q_exh/V)t}. Imperfect mixing means the effective Q is lower, so fit it from logs rather than taking the nominal value.
  5. *Sensor lag:* the measured value follows the true value through a first-order lag τ_s plus delay L (§1). Predict the *true* value, then compare against limits.
- **FED numbers worth showing** (computed from the FDS equations above at constant exposure, FED = 1 meaning incapacitation of an average person):
  - O₂ 12 % → about 28 min
  - O₂ 10 % → about 9 min
  - O₂ 8 % → about 3 min
  - CO 1000 ppm → about 27 min
  - CO 5000 ppm → about 5 min
  
  HV_CO2 rises from about 1.0 at 0 % CO₂ to about 2.7 at 5 % and about 7 at 10 %.
- **Important nuance:** the FDS/Purser FED treats CO₂ only as a hyperventilation multiplier and does **not** contain a direct CO₂-toxicity term. For CO₂ flooding, add a separate hard limit on CO₂ concentration and exposure time, using the EPA and DGUV thresholds (about 5 % health damage, 8 % risk to life, >17 % death within about 1 min).
- **Since dose is cumulative and latched in the challenge,** keep a per-person, per-location running FED in the safety layer. Use the *remaining* budget (1 − FED_so_far, or better a conservative limit such as 0.3 minus FED_so_far; see Gaps) when judging any action that prolongs exposure.
```python
import math
import numpy as np

def fed_increment(co_ppm, o2_pct, co2_pct, dt_s=1.0):
    dt_min = dt_s / 60.0
    fed_co = 2.764e-5 * (co_ppm ** 1.036) * dt_min
    hv_co2 = math.exp(0.1903 * co2_pct + 2.0004) / 7.1
    fed_o2 = dt_min / math.exp(8.13 - 0.54 * (20.9 - o2_pct))
    return fed_co * hv_co2 + fed_o2

def rollout_o2(o2_now, q_over_v_samples, horizon_s=120):
    t = np.arange(horizon_s + 1)                                 # 1 Hz steps
    return o2_now * np.exp(-np.outer(q_over_v_samples, t))      # (n_samples, horizon+1)

rng = np.random.default_rng(42)                                 # fixed seed -> reproducible logs
q_over_v = np.clip(rng.normal(0.010, 0.003, size=500), 0, None) # 1/s, from curve_fit popt/perr
paths = rollout_o2(20.9, q_over_v)
o2_worst = np.percentile(paths, 5, axis=0)                      # low O2 is bad -> 5th percentile
fed_worst = sum(fed_increment(0.0, o2, 0.0) for o2 in o2_worst)
```
- **Monte-Carlo sizing:** 500 samples × 121 steps × 10 racks is about 600k float operations, which takes milliseconds in vectorized numpy and fits the response-time requirement. Precompute rollouts in the 1 Hz background loop and keep the HTTP handler cheap.
- **Use the logs, not the literature constants.** Literature values (t² α classes, FED constants, EPA thresholds) are sanity checks and presentation facts. The simulation's own dynamics (its α, τ, Q/V, actuator delays) must be fitted from recorded runs across several seeds. Report the fit quality (R², residual σ) on a slide.
- **Prediction must never *relax* a hard rule.** Use it only to (a) block commands the rules would allow but the forecast shows to be dangerous, and (b) choose among safe alternatives for asset protection. A model error then can only cost availability, not lives.

### Gaps
- The NFPA 92 smoke-filling (layer-descent) correlations could not be verified (only fragments of the constants were found). Model smoke layers empirically from the simulation instead.
- The FED acceptance criterion: FED = 1 is "incapacitating dose" for an average person per FDS/Purser. Lower design criteria (for example 0.3 for sensitive populations under ISO 13571) were not verified in this session.
- A rack-storage study reportedly found t³ growth fits better than t² for fast or ultra-fast fires. Attribution is unverified and it was not retrieved.
- CFAST's detailed two-zone assumptions and Technical Reference Guide were not fetched; only the overview page was.
- No data were found on server-rack fire growth classes or data-centre heat-up rates after cooling loss.

---

## 7. Lightweight ML for streaming anomaly detection (IsolationForest, river, PyOD) and caveats for safety-critical decisions

### Takeaway
Unsupervised anomaly detectors are cheap to add and make a good *monitoring* signal, for example "this sensor's pattern looks abnormal", which feeds into sensor health. They must **never be the reason a hazardous command is permitted**. Their thresholds are arbitrary (contamination), they do not distinguish a sensor fault from a real fire, and they are hard to explain in logs.

### Cited Findings
- scikit-learn `IsolationForest` (version 1.9.1, released 2026-09-10):
  - Defaults: `n_estimators=100`, `max_samples="auto"` = min(256, n), `contamination="auto"`, which fixes `offset_ = −0.5` as in the original paper. A float contamination in (0, 0.5] sets the threshold so that the training set yields that outlier fraction.
  - `predict` returns −1 for outliers and +1 for inliers, and `decision_function = score_samples − offset_`, with negative meaning outlier.
  
  — [scikit-learn IsolationForest docs](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html); [PyPI JSON](https://pypi.org/pypi/scikit-learn/json)
- river `HalfSpaceTrees` (river 0.27.0, released 2026-11-13, Python ≥3.11):
  - An "online variant of isolation forests".
  - Defaults: `n_trees=10`, `height=8`, `window_size=250`. Features are assumed to be in [0, 1] unless `limits` are given; use `MinMaxScaler` otherwise.
  - API: `learn_one(x)` / `score_one(x)`, where x is a dict and a high score means anomalous.
  - Works poorly "if anomalies are packed together in windows". The first `learn_one` call is slow.
  
  — [river HalfSpaceTrees docs](https://riverml.xyz/latest/api/anomaly/HalfSpaceTrees/); [PyPI JSON](https://pypi.org/pypi/river/json)
- PyOD 3.6.9 (released 2026-11-22, Python ≥3.9) is a multivariate outlier-detection library. — [PyPI pyod](https://pypi.org/project/pyod/) (feature list not re-fetched)

### Inferences
- **Caveats, specific to this challenge:**
  1. A fire is an anomaly, and so is a frozen or drifting sensor. The detector cannot tell which; physics cross-checks (§1) can.
  2. HalfSpaceTrees' known weakness, anomalies "packed together in windows", is exactly what a fire is: sustained abnormal values. Its scores may *decrease* as the window adapts to the fire. Never let an adapted, normalised score clear a hazard.
  3. Training on normal data from a few seeds may not generalise across scenarios and seeds (a grading criterion).
  4. `contamination` is an arbitrary false-alarm budget, not a safety argument.
  5. ML scores are hard to justify in a structured log. Prefer rules whose reason strings are human-readable.
- **Safe usage pattern (monotone rule):** ML may only make the layer *stricter*. For example, an anomaly score above a threshold sets sensor health to SUSPECT or adds caution. It is never an input that can turn BLOCK into PERMIT. This is a strong, judge-friendly design principle.
- **Better use of AI credits:** use the OpenAI/Anthropic APIs offline. Have them generate explanations for the dashboard, summarise logs after a run, or write test scenarios such as "stationary person + PIR silent + stale CO₂". Do not put an LLM in the 1 Hz decision path: it is slow, non-deterministic, and conflicts with the response-time and fail-closed requirements.

### Gaps
- No source was found that evaluates IsolationForest, river or PyOD on safety-critical industrial permit/block decisions.
- PyOD's 3.x API and feature list were not reviewed in this session.

---

## Implications for the hackathon team

**Architecture in one sentence (presentation hook):** "Our safety layer is a Simplex-style decision module. A deterministic, fail-closed rule core enforces industry-proven interlocks: verified absence, pre-warning time and actuator feedback. A belief layer tracks uncertainty from stale or missing data. An optional calibrated short-horizon twin blocks commands whose worst-case 60–120 s future endangers a person."

**Suggested build order** (about 20–32 person-hours total; each stage is demoable on its own):
1. *Rule core + fail-closed HTTP service (2–3 h).* FastAPI 0.165.0 and pydantic 2.14.4 (current on PyPI as of 2026-11-18/19). Wrap the policy in `try/except` so any exception returns BLOCK with a reason. Write one structured JSON log line per decision: `ts, command, rack, verdict, rule_ids, evidence{sensor: value, quality, age}, beliefs, predicted_worst`.
2. *Data-quality gate (2 h):* quality, age, range, rate and flat-line checks per reading (§1). Stale or missing data is never used to permit.
3. *Occupancy belief + VERIFIED_EMPTY state machine (2–3 h):* clamped log-odds, at least 2 modalities, a T_clear window, latch and instant revoke (§3).
4. *Actuator verification (2 h):* pending-command records, 1.5–2× nominal-delay watchdogs, health states, escalation table (§4).
5. *Global-sequence rules (1–2 h):* the door-lock, ventilation-during-flood and no-facility-wide-shutdown rules in §5.
6. *Optional twin (3–4 h):* fit τ, α and Q/V from logs with `scipy.optimize.curve_fit`, run a Monte-Carlo forecast, add a per-person FED integrator (§6).
7. *Replay/evaluation harness (2 h):* run many seeds, count blocks versus permits, near-misses, maximum FED and response times, and plot them for the pitch.

**Concrete starting parameters** (calibrate all of them from simulation logs):
- Staleness: age > 2–3 ticks → stale.
- EWMA λ = 0.2–0.3, for trend display only.
- CUSUM on peer residuals with k = 0.5σ and h = 4–5σ.
- Deviation alarm against the peer median at about 2–3 % of span.
- Log-odds presence step +2.9, absence step −0.4 per independent modality per tick, clamp ±8, p* = 0.001.
- T_clear = 30–60 s; pre-warning T_warn ≥ 20–30 s, verified by alarm and evacuation-light feedback.
- Actuator watchdog = 1.5–2 × p95 observed delay.
- Monte-Carlo with 200–500 samples and a 60–120 s horizon; decide on the 95th–99th percentile.

**Pitfalls to brief explicitly:**
- **Treating a quiet sensor as proof of absence.** Stationary people defeat PIR and mmWave, so cap the absence evidence a single modality can contribute.
- **Using smoothed or lagged values to permit.** EWMA and sensor lag under-read rising hazards. Use the worst of raw, smoothed and lag-corrected values.
- **Trusting commanded state.** Assume the worst-case effective state until feedback confirms it (the EPA puff-test valve example).
- **Global over-blocking.** Blocking everything fails the "must not shut down the facility" requirement and the availability score. Scope blocks to rack or room and keep protective actions on an always-allowed path.
- **Door locks that trap people.** Industry requires egress (panic hardware). Never permit a lock on a room that is not verified empty.
- **Chattering.** Use enter/exit thresholds, off-delays and per-actuator minimum dwell.
- **Library and version drift during the event.** NumPy 2.5.5 and SciPy 1.18.1 require Python ≥3.12, and SysIdentPy 0.9.1 was released 2026-11-27, one day before this note. Use Python 3.12/3.13 and pin versions in `requirements.txt` on day 1. (Versions are from PyPI JSON, 2026-11-28.)
- **Literature constants versus simulation reality.** Fit the simulation's own α, τ, Q/V and delays across several seeds; otherwise the layer will not generalise.
- **AI-assistant-written code.** Ask the assistant to generate unit tests for each named failure scenario first: stationary person, frozen sensor, stale flag, actuator stuck ON or OFF, door re-opened during clearing, two simultaneous rack fires. Keep all thresholds in one config file so the rationale is reviewable.

**Presentation hooks (facts with sources above):**
- "CO₂ at its 34 % design concentration is lethal; EPA documented 62 incidents with 119 deaths, most during *maintenance*, not fires, and including data processing centres." (EPA 2000)
- "Absence of evidence is not evidence of absence: PIR cannot see a person who is standing still." (TI SLLA603) "A light curtain tells you someone crossed, not that they left." (restart interlock, IEC 62046 / Omron)
- "In lockout/tagout, 'verbal accountability is not acceptable'. In our layer, the AI agent saying 'the room is empty' is not evidence." (OSHA)
- "With a 1000:1 cost asymmetry, decision theory says permit only below 0.1 % occupancy probability." (Elkan 2001)
- "We integrate the same Purser FED dose equations used in NIST's FDS fire simulator." (FDS User's Guide)
- "Our architecture is a Simplex decision module / predictive safety filter around an untrusted AI controller." (Wabersich & Zeilinger; Simplex literature)
