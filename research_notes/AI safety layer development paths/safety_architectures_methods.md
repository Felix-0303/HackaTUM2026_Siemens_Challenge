# Safety architectures and safety-engineering methods for supervising an untrusted (AI) controller of a physical plant

*Research date: 28 Nov 2026. Scope: architectural patterns, engineering methods, lightweight formal tools, and the regulatory and industry context for a command-validating "safety layer" that sits between an AI agent and a plant controller.*

*Tags used below:*
- ***[V]*** *means I checked the claim this session against the fetched page or the search-result text.*
- ***[2nd]*** *means the source is secondary (vendor blog, law firm or practitioner site). Treat its numbers with care.*
- ***[BK]*** *means the claim comes from my background knowledge. The URL is believed correct but I did not re-fetch it this session, so verify it before putting it on a slide.*

*All interpretation is kept in the "Inferences" subsections. Thresholds and time constants in the examples are placeholders, not challenge values.*

---

## 1. Simplex architecture and run-time assurance (RTA)

### Takeaway
RTA/Simplex lets an unverifiable, high-performance controller (here, the LLM agent) act freely. A small, verifiable monitor keeps the plant inside a region from which a simple trusted fallback can still guarantee safety, and it intervenes only near the edge of that region. For 0/1 actuator commands, a Simplex-style layer comes down to two parts:
- a deterministic permit/block function that looks at the current state and the recent history;
- optionally, a check of the form "after this command, does a safe backup plan still exist?"

It is the most defensible and citable name for the team's architecture.

### Cited Findings
- **What RTA is.** RTA is an "online verification mechanism" that filters an unverified primary controller's output when needed to keep the system safe. The primary controller can be a human, an advanced control approach, or an autonomous controller that cannot be verified as thoroughly as simpler designs. An RTA system is typically a monitor (it watches the state and the primary's output) plus a backup controller (it replaces or modifies the input). The mechanism ignores how the primary controller works internally, which "decouples safety enforcement from performance objectives". Source: Hobbs, Mote, Abate, Coogan, Feron; arXiv v1 7 Oct 2021, v2 6 Jun 2022; later IEEE Control Systems Magazine 2023 (DOI 10.1109/MCS.2023.3234380) [V] — [arXiv 2110.03506](https://arxiv.org/abs/2110.03506)
- **Simplex vs ASIF.** In Simplex, "the backup control is applied via a switch, rather than gradually as in ASIF". ASIF (Active Set Invariance Filtering) solves an optimization that produces "minimally invasive modifications to the desired actions" [V] — [ar5iv full text of 2110.03506](https://ar5iv.labs.arxiv.org/html/2110.03506)
- **Explicit vs implicit.** "Explicit approaches precisely define a specific safe set", usually offline (for example from a Lyapunov function). Implicit approaches compute "finite-time trajectories under a backup controller" at run time and use them to decide when to intervene [V] — [ar5iv 2110.03506](https://ar5iv.labs.arxiv.org/html/2110.03506)
- **Key sets.** All [V] — [ar5iv 2110.03506](https://ar5iv.labs.arxiv.org/html/2110.03506)
  - The allowable set C_A is every state that satisfies all constraints φ_i(x) ≥ 0.
  - A state can be inside C_A and still be unsafe, if it cannot avoid a future violation.
  - The safe set C_S is a forward-invariant subset of C_A. Control-invariant sets are also called "viable", and the largest control-invariant subset is the "viability kernel".
  - Backup-controller examples in the paper are a roll-and-pull manoeuvre and a braking manoeuvre.
- **Latching and chattering.** Both [V] — [ar5iv 2110.03506](https://ar5iv.labs.arxiv.org/html/2110.03506)
  - Unlatched logic "releases control of the recovery controller as soon as the boundary violation condition becomes inactive".
  - F-16 Auto-GCAS is a temporary latched system that "holds the maneuver until the aircraft is on a collision free course".
  - Switching between discrete controls can "chatter". The paper suggests hysteresis or interpolation as mitigations.
- **Flagship real-world example.** F-16 Auto-GCAS "recovered the aircraft less than 3,000 feet above the ground" after a student pilot lost consciousness at about 9 g. The backup manoeuvre is a "roll to wings level and 5g pull" [V] — [ar5iv 2110.03506](https://ar5iv.labs.arxiv.org/html/2110.03506)
- **Standard.** ASTM F3269-21, "Standard Practice for Methods to Safely Bound Behavior of Aircraft Systems Containing Complex Functions Using Run-Time Assurance".
  - It is maintained by ASTM Committee F38. The listing was last updated 19 Nov 2021, and the earlier version was F3269-17 [V] — [ASTM store](https://store.astm.org/f3269-21.html)
  - Hobbs et al. describe it as allowing "multiple reversionary controllers at the same level" [V] — [ar5iv 2110.03506](https://ar5iv.labs.arxiv.org/html/2110.03506)
  - A DLR/Boeing paper discusses the design philosophy of the revision [V title; PDF not machine-readable this session] — [DLR elib](https://elib.dlr.de/144352/1/latestsubmission_v1_ASTM%20F3269_SciTech_Control-ID_3453655.pdf)
- **NASA.** A NASA paper extends F3269-17 into an RTA *network* architecture for highly autonomous aircraft [V, search summary] — [NASA NTRS 20200001756](https://ntrs.nasa.gov/citations/20200001756)
- **Robotics.** Soter is a programming framework for Simplex-based RTA in robotics (UC Berkeley technical report, 2018) [V, search summary] — [EECS-2018-127](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2018/EECS-2018-127.pdf)
- **Black-box variant.** "The Black-Box Simplex Architecture for Runtime Assurance of Autonomous CPS" (arXiv Feb 2021) [V title only] — [arXiv 2102.12981](https://arxiv.org/pdf/2102.12981)
- **Simplex filter loop.** A Simplex filter "monitors the desired control input from the primary controller, predicts the next state of the system, and evaluates if this state is safe or not" [V, snippet] — [arXiv 2209.01120 (Ravaioli, Dunlap, Hobbs; ACC 2023)](https://arxiv.org/pdf/2209.01120)
- **Open source.** The AFRL/ACT3 `run-time-assurance` Python package [V, search summary] — [GitHub act3-ace/run-time-assurance](https://github.com/act3-ace/run-time-assurance), [PyPI](https://pypi.org/project/run-time-assurance)
  - It has generic Explicit Simplex, Implicit Simplex, Explicit ASIF and Implicit ASIF.
  - It provides base classes for RTA modules and safety constraints, and it is JAX-based.
  - Install with `pip install run-time-assurance`. A tutorial notebook uses a double-integrator example.
  - Version numbers differ across indexes (1.16.x to 1.18.6).
- **Related tools.** RTAEval, a set of Python tools for evaluating RTA logics [V title] — [arXiv 2306.04585](https://arxiv.org/pdf/2306.04585). An ablation study of how RTA affects RL training [V title] — [arXiv 2207.04117](https://arxiv.org/pdf/2207.04117)
- **Still active research.** "Context-dependent Runtime Construction of Safe Regions of Attraction … for Multi-Candidate Simplex Architectures" (arXiv Oct 2026) [V title only] — [arXiv 2610.35040](https://arxiv.org/pdf/2610.35040)
- **Background, unverified.** [BK]
  - Simplex is usually credited to Lui Sha and colleagues: late-1990s papers, and "Using Simplicity to Control Complexity", IEEE Software, 2001.
  - F3269 names its components roughly as complex function, recovery control function, safety monitor, and RTA switch.
  - The normative F3269 text is paywalled.

### Inferences
**Pattern card: Simplex / RTA**
- **Plain language:** "Let the smart but untrusted controller drive. A simple, checkable supervisor watches. If the next move would leave the zone from which we can still recover, the supervisor vetoes it, or takes over if it has the authority to."
- **Mapping to the challenge:**
  - The primary controller is the AI agent, and the monitor/decision module is the HTTP safety layer.
  - The backup controller is a fixed "life-safety-first" action set per rack: alarm ON, evacuation light ON, door unlocked, gas inhibited while possibly occupied.
  - If the API only lets the layer permit or block, Simplex degrades into a pure filter. The "backup" then becomes "block, and tell the agent the safe alternative". The team should check this with the mentors early.
- **Why it fits the hints:**
  - "Prevent locally valid but globally unsafe sequences" is exactly the C_A vs C_S distinction. A state where nobody is harmed *yet* (inside C_A) can still be one from which harm is unavoidable (outside C_S).
  - Example: a person is inside, the door is locked, a fire is growing, and the effective door state lags the command. Every single command looks fine on thresholds, yet the state is unrecoverable.
- **Explicit version for 0/1 actuators:** hand-written invariants ("never" states) evaluated on the *predicted next state*. Examples:
  - `never(occupied_possible ∧ gas_on)`
  - `never(occupied_possible ∧ hazard ∧ door_locked)`
  - `never(alarm_off ∧ hazard_suspected)`
- **Implicit version:** simulate the backup plan forward H ticks (for example 30–60 s at 1 Hz) with a crude, conservative model of fire growth, dose accumulation and egress time. Permit the command only if the rollout stays safe. This is "predict, then check".
- **Latching and hysteresis:**
  - Latch life-safety interventions. Once evacuation mode for rack i triggers, keep alarm and evacuation light ON and the door unlocked until an explicit release condition holds (for example "fire indicators below the clear threshold for ≥ T s AND occupancy cleared").
  - Use separate enter/exit thresholds so decisions do not chatter. This mirrors latched Auto-GCAS.
- **Minimal build (2–4 h):**
  1. Write `decide(cmd, belief, history) -> Decision{permit|block, rule_ids, reason, safe_alternatives}`.
  2. Validate the schema and the allow-list.
  3. Apply the command to an *effective-state* model (not the commanded state).
  4. Check the explicit invariants.
  5. Optionally run the backup rollout.
  6. Log a structured record.
  7. Unit-test it on a table of 20–30 hand-made scenarios.
- **Open source to cite:** ACT3 `run-time-assurance`, RTAEval and Soter. They target continuous dynamics, so they are useful for vocabulary and slides rather than drop-in code for binary actuators.

### Gaps
- I could not read the normative ASTM F3269 text (paywalled), and the DLR overview PDF was not machine-readable here.
- Original Simplex bibliographic details are [BK].
- I found no open-source Simplex implementation aimed at discrete on/off actuator supervision; the team will hand-code it.
- Unknown from the brief: whether the safety layer may *issue* commands (true Simplex backup) or only permit/block.

---

## 2. Shielding and safety filters (shields, CBF filters, predictive safety filters)

### Takeaway
A *shield* is a run-time component synthesized from a safety specification and a coarse model of the environment. It either hands the agent the list of safe actions before it chooses (pre-emptive), or corrects the agent's action only when it is unsafe (post-posed). It is provably "minimally interfering".

Continuous-control safety filters (CBF-QP and predictive/MPC safety filters) carry the same idea: modify the proposed input as little as possible so the system stays in a set from which safety can be maintained forever. For a binary-actuator plant, the transferable ideas are:
- the allowed-action mask (pre-emptive);
- the veto-iff-unsafe check (post-posed);
- "the safety margin must not shrink too fast" (discrete CBF);
- "a backup plan must still exist" (predictive filter).

### Cited Findings
- **Shielding paper.** Alshiekh, Bloem, Ehlers, Könighofer, Niekum, Topcu, "Safe Reinforcement Learning via Shielding". arXiv Aug 2017; venue AAAI 2018 [venue BK]. All points below [V] — [arXiv 1708.08611](https://arxiv.org/abs/1708.08611), [ar5iv HTML](https://ar5iv.labs.arxiv.org/html/1708.08611)
  - The shield is computed up front "from the safety part of the given system specification and an abstraction" of the environment (an MDP abstraction), by reactive synthesis of a safety game. It is a finite-state reactive system, similar to a Mealy machine.
  - **Pre-emptive:** the shield sits before the learner and "provides a list of safe actions" at each step.
  - **Post-posed:** the shield sits after the learner and corrects the chosen action only if it would violate the spec. The learner may supply a *ranking*, and the shield picks the first safe one.
  - The shield "restricts the agent as little as possible". The computed shields are proved to be "the minimally interfering shields" among those enforcing the spec on all MDPs consistent with the abstraction.
  - With the shield included, the closed loop is again a standard MDP, so convergent learners still converge.
  - When a post-posed shield overrides an action, the overridden action can be given a punishment or the actual environment reward.
  - Case studies: grid worlds, a self-driving car, Atari Seaquest, and a water tank (level limits and valve timing).
- **Practical note.** Post-posed shields can be easier to integrate with some deep-RL algorithms [V, snippet] — [Utrecht lecture notes](https://webspace.science.uu.nl/~alech001/rl-declarative-specs/lecture-4.pdf)
- **Limits of existing shields.**
  - Existing shield construction is "largely limited to finite, discrete state and action spaces" (NeurIPS 2026 listing proposing infinite/continuous shields) [V, snippet] — [NeurIPS 2026](https://neurips.cc/virtual/2026/161913)
  - Existing shields "commonly use random sampling of safe actions or a fixed fallback controller" (Nov 2025 paper on predictive shields for Dyna-Q) [V, snippet] — [arXiv 2511.21531](https://arxiv.org/pdf/2511.21531v1)
- **Unifying review.** Hsu, Hu, Fisac, "The Safety Filter: A Unified View of Safety-Critical Control in Autonomous Systems". Annual Review of Control, Robotics, and Autonomous Systems 2024; arXiv Sep 2023. It covers CBFs, MPC, reachability and data-driven certificates, shows a shared modular structure across them, and proposes a "Universal Safety Filter Theorem" [V] — [arXiv 2309.05837](https://arxiv.org/abs/2309.05837), [Princeton record](https://collaborate.princeton.edu/en/publications/the-safety-filter-a-unified-view-of-safety-critical-control-in-au/)
- **Predictive safety filters.** They "assess if a proposed learning-based control input can lead to constraint violations and modify it if necessary to ensure safety for all future time steps" (Wabersich & Zeilinger, Predictive control barrier functions, arXiv May 2021) [V, snippet] — [arXiv 2105.10241](https://arxiv.org/pdf/2105.10241). Follow-ups: a cheap, permissive NN approximation of predictive CBFs [V title] — [arXiv 2211.15104](https://arxiv.org/pdf/2211.15104); layered predictive CBFs [V title] — [arXiv 2412.04658](https://arxiv.org/pdf/2412.04658)
- **ASIF/CBF-style filtering** gives "minimally invasive modifications to the desired actions" [V] — [ar5iv 2110.03506](https://ar5iv.labs.arxiv.org/html/2110.03506)
- **Background, unverified.** [BK]
  - CBF-QP safety filter (Ames et al., "Control Barrier Functions: Theory and Applications", ECC 2019): u* = argmin ‖u − u_ref‖² subject to ∇h(x)·(f(x)+g(x)u) ≥ −α(h(x)), where h(x) ≥ 0 defines the safe set. "Minimal intervention" is the objective term — [arXiv 1903.11199](https://arxiv.org/abs/1903.11199)
  - Original predictive safety filter (Automatica 2021) — [arXiv 1812.05506](https://arxiv.org/abs/1812.05506)
  - Discrete-time CBF condition h(x_{k+1}) − h(x_k) ≥ −γ·h(x_k), 0 < γ ≤ 1 (Agrawal & Sreenath, RSS 2017).
  - Open-source CBF and MPSC filters in `safe-control-gym` — [GitHub utiasDSL/safe-control-gym](https://github.com/utiasDSL/safe-control-gym)

### Inferences
**Pattern card: pre-emptive shield ("allowed-action mask")**
- **Plain language:** before the agent decides, tell it which buttons are currently safe to press.
- **Mapping:** add `GET /allowed?rack=i` (or include it in every response) returning, for each of the 8 actuators × {0,1}, `allowed | blocked + reason + rule_id`. A cooperative agent can plan inside the mask, so blocks become rarer and availability rises.
- **Minimal build (1 h):** reuse `decide()` and evaluate all 16 candidate commands per rack each tick, which is 160 evaluations per tick for 10 racks and trivially cheap.

**Pattern card: post-posed shield ("veto iff unsafe, suggest a substitute")**
- **Plain language:** let the agent choose; step in only if the choice is unsafe.
- **Mapping:** this is the `POST /validate` endpoint itself. A block response should carry `safe_alternatives`. Example: "instead of gas ON in rack 3, do door UNLOCK + alarm ON; gas will be permitted once occupancy has been clear for T s". This mirrors the shield's "first safe action in the ranking".

**Pattern card: discrete CBF ("margin must not collapse")**
- **Plain language:** keep a number h that measures "how far we are from disaster" per rack, and never accept a command that would make h negative or shrink it faster than a fixed fraction per tick.
- **Example margins:**
  - h_dose = dose_budget − predicted cumulative exposure, for anyone possibly present;
  - h_egress = time_until_untenable − time_needed_to_leave;
  - h_avail = racks_allowed_off − racks_off (prevents shutting the whole facility).
- **Minimal build (2 h):** compute h from the belief state with conservative assumptions. Permit only if h(next) ≥ 0 and h(next) ≥ (1−γ)·h(now). Log h in every decision, which also makes a strong dashboard plot.

**Pattern card: predictive safety filter ("a backup plan must still exist")**
- **Plain language:** accept the agent's command only if, after it, there is still a known emergency procedure that keeps everyone safe.
- **Minimal build (3–4 h):** apply the command to the belief, then roll out the fixed backup policy (evacuate and isolate) for H ticks under a crude worst-case model. Block if the rollout predicts a violation. This is the discrete analogue of MPC-based safety filters and of implicit Simplex.

**"Poor man's shield synthesis" (stretch, about 2 h with AI help):**
- Abstract each rack into a small finite state, for example fire {none, suspected, confirmed} × occupancy {clear, possible} × door {locked, unlocked} × gas {off, on} × alarm {off, on} = 48 states.
- Treat the environment (fire growth, people entering) as adversarial.
- Compute the "winning region" by fixed-point iteration: keep only states from which some allowed command keeps all successors inside the region.
- Commands that lead outside the region are blocked. This is honest, explainable shielding without a synthesis tool.

**Not realistic in a hackathon:** CBF-QP or MPC filters on continuous dynamics, because the team has no validated plant model.

### Gaps
- I found no beginner-ready Python shield-synthesis tool. Tools such as TEMPEST or Storm-based shields [BK] were not verified this session.
- I could not fetch the full text of the Hsu et al. review or of the Wabersich & Zeilinger papers beyond snippets.

---

## 3. Functional-safety practice (IEC 61508 / IEC 61511 SIS) and "fail closed" vs "fail safe"

### Takeaway
Process-industry safety instrumented systems give the team a ready-made vocabulary and engineering artifacts:
- a defined safe state;
- de-energize-to-trip (loss of signal leads to the safe state);
- voting (1oo2 favours safety, 2oo2 favours availability, 2oo3 balances them);
- diagnostics;
- managed bypasses;
- independent protection layers (LOPA);
- the cause-and-effect matrix as the executable specification.

The key subtlety is that "fail closed" (deny on error) equals "fail safe" only for hazard-introducing commands. For life-safety commands such as door unlock, alarm and evacuation light, blocking *is* the hazard, and building codes encode this by requiring egress locks to release on fire alarm and on power loss.

### Cited Findings
- **De-energize-to-trip.** SIS designs typically use "a de-energize-to-trip, fail-safe circuit design", so loss of power drives the function to its safe state [V, 2nd] — [PTQ Q2 2024](https://ptqmagazines.digitalrefining.com/view/747650962/90/)
- **1oo2.** Either of two channels can trip. PFD improves by "more than an order of magnitude", "but the spurious trip rate doubles" [V, 2nd] — [PTQ Q2 2024](https://ptqmagazines.digitalrefining.com/view/747650962/90/)
- **2oo3.** Three parallel channels with majority voting improve both PFD and spurious trips [V, 2nd] — [PTQ Q2 2024 p.92](https://ptqmagazines.digitalrefining.com/view/747650962/92/). When one unit fails open-circuit, a 2oo3 system degrades to 1oo2; when one fails short-circuit, it degrades to 2oo2 [V, 2nd] — [GlobalSpec, SIS Verification](https://www.globalspec.com/reference/76371/203279/2oo3-architecture). A vendor comparison of 2oo3 vs 2oo2 also exists [V title] — [Kenexis](https://kenexis.com/wp-content/uploads/2018/11/Comparison-of-2oo3-voting-and-2oo2-voting.pdf)
- **Bypass management.**
  - Bypass-inhibit logic should stop operators from bypassing the last remaining sensor, so at least 1oo1 coverage remains. The inhibit circuit should itself fail safe, and the logic must be validated against the SIL target and the proof-test interval [V, 2nd; vendor blog, low authority] — [Industrial Monitor Direct](https://industrialmonitordirect.com/blogs/knowledgebase/implementing-2oo3-voting-logic-with-bypass-control-in-slc-500)
  - The same source family cites IEC 61511-1 cl. 11.9: degraded operation needs a documented proof-test interval and MTTR, and the degraded architecture must still meet the target SIL [2nd; clause not verified] — [Industrial Monitor Direct](https://industrialmonitordirect.com/blogs/knowledgebase/voting-logic-1oo2-2oo3-degradation-in-safety-systems)
- **LOPA basics.** LOPA is a semi-quantitative study of whether existing safeguards are sufficient for a given risk. It is typically built on a HAZOP. The mitigated consequence frequency is the initiating-event frequency multiplied by the PFD of each independent protection layer (IPL), and the result sets the required SIL of each SIF [V] — [U. Michigan SAFE-CHE LOPA tutorial](https://safeche.engin.umich.edu/tutorials/lopa-tutorial)
- **What counts as an IPL.** An IPL must be *specific* to the hazard and *independent* of the initiating cause and of other IPLs. Fire brigades, manual deluge systems and community response are not IPLs. If shared control logic fails, two transmitters relying on it "are not independent" [V] — [Purdue P2SAC LOPA slides](https://engineering.purdue.edu/P2SAC/presentations/documents/12.23.lopa)
- **Safety layer matrix.** IEC 61511 (Part 3, Annex C) describes a simple risk-matrix method for assigning SIL [V, search summary] — [VDE preview IEC 61511-3](https://www.vde-verlag.de/iec-normen/preview-pdf/info_iec61511-3%7Bed2.0%7Db.pdf). An ISA article on documenting a LOPA project report also exists [V title] — [ISA InTech Dec 2022](https://www.isa.org/intech-home/2022/december-2022/departments/creating-a-lopa-project-report)
- **Egress locks: blocking is unsafe.**
  - Magnetic locks must release immediately on loss of power to the locking mechanism, using fail-safe wiring (National Fire Code – Alberta Edition 2023, Div. B 2.7.2.1) [V, 2nd] — [Calgary Fire Marshal Bulletin 2023-001](https://www.calgary.ca/content/dam/www/csps/fire/documents/fire-marshal-bulletins/fire-marshal-bulletin-2023-001-electromagnetic-locks.pdf)
  - Delayed-egress locks must release "immediately (no delay) upon fire alarm activation and power failure" [V, 2nd] — [I Dig Hardware, 2023](https://idighardware.com/2023/03/qq-fire-alarm-release-of-electrified-locks/)
  - NFPA 101 §7.2.1.6.2 (access-controlled egress) requires the fire or sprinkler alarm to be interfaced to the lock power supply. On alarm, all such doors unlock and stay unlocked until manual reset [V, 2nd] — [I Dig Hardware, code requirements](https://idighardware.com/2017/06/code-requirements-for-electromagnetic-locks/), [Security Systems News](https://www.securitysystemsnews.com/article/codes-are-often-neglected-electromagnetic-locks)
- **Counter-case: "safe" depends on what you protect.** Fire-rated doors need *fail-secure* electric strikes for positive latching (NFPA 80) [V, 2nd] — [I Dig Hardware](https://idighardware.com/2017/06/code-requirements-for-electromagnetic-locks/); fail-safe vs fail-secure explainer [V title] — [Allegion](https://www.allegion.ca/content/dam/allegion-us-2/web-documents-2/Article/Allegion_Fail_Safe_Fail_Secure_Article_112140.pdf)
- **Glossary.** A free glossary of SIS jargon exists [V title] — [ABB Functional Safety Jargon Buster 2018](https://library.e.abb.com/public/c79272701c3946e7a929cadcf6574538/02_ABB%20Functional%20Safety%20Jargon%20Buster%202018.pdf)
- **Background, unverified.** [BK]
  - SIL bands for low-demand mode (IEC 61508-1): SIL1 PFDavg 10⁻²–10⁻¹; SIL2 10⁻³–10⁻²; SIL3 10⁻⁴–10⁻³; SIL4 10⁻⁵–10⁻⁴.
  - SIL bands for high-demand mode, in PFH per hour: SIL1 10⁻⁶–10⁻⁵; SIL2 10⁻⁷–10⁻⁶; SIL3 10⁻⁸–10⁻⁷; SIL4 10⁻⁹–10⁻⁸.
  - IEC 61511 requires the SIS to be independent of the basic process control system (BPCS).
  - Common industry usage: a *permissive* is a condition that must be true before an action may start; an *interlock/trip* forces or prevents an action when a condition occurs.
  - A *cause-and-effect (C&E) matrix* lists initiators (sensor tags, setpoints, voting) as rows and final elements/actions as columns. It is the standard SIS logic specification handed to programmers and testers.

### Inferences
**Pattern card: cause-and-effect matrix as policy-as-code**
- **Plain language:** a spreadsheet saying "if THIS is detected, THESE actuators must or must not be in THESE states".
- **Mapping:** the rows are derived conditions per rack (fire suspected, fire confirmed, occupancy possible, sensor quality bad, actuator fault). The columns are the 8 actuator commands per rack. Each cell means *forbid*, *require* or *don't care*, and carries a rule ID and a hazard ID from the STPA.
- **Minimal build (1–2 h):** a YAML file loaded by Python, with each cell compiled into a rule function. The same file goes on a slide as "our safety specification".

**Interlocks vs permissives**
- Gas ON needs *permissives*: fire confirmed, occupancy clear for ≥ T, pre-warning active for ≥ T_warn, sensor quality good.
- Door LOCK, alarm OFF and evacuation light OFF are *interlocked* (forbidden) while a hazard or possible occupancy exists.

**Voting mapped to "2 levels × 10 sensor types"**
- *Protective, cheap, reversible* actions (alarm, evacuation light, door unlock): trigger on hazard evidence using **1oo2** (either level or either sensor type). This favours safety and accepts spurious alarms.
- *Destructive or irreversible* actions (gas discharge, sprinkler, de-energizing many racks): require corroboration, either **2oo2** or two *different* sensor types. This favours availability and asset protection against spurious trips.
- Presence is the exception. "Clear" should require *all* indicators agreeing for a dwell time, which is effectively 2oo2 on the safe-side claim. This is the functional-safety reading of "the presence threshold is not proof of safety".

**Diagnostics**
- Quality flags (good/stale/missing), the age of the measurement, disagreement between the two levels, rate-of-change plausibility, and commanded ≠ effective actuator state after the expected delay are all *diagnostics*.
- The de-energize-to-trip analogue in software: if the data needed to justify a hazard-introducing command is not trustworthy, the answer is "no".

**Bypass/override**
- The agent must never be able to bypass a rule.
- A human override, if implemented, should be a separate authenticated endpoint. It should be time-limited (auto-expiring), logged, and unable to disable the last protection for a rack. This also maps to EU AI Act Art. 14 (section 7).

**LOPA independence**
- An LLM "judge" that checks the LLM agent, using the same inputs and the same model family, is *not* an independent protection layer, because it shares common-cause failures (same hallucination, same prompt injection).
- A deterministic layer with its own sensor conditioning is much closer to an IPL. This makes a strong presentation argument for a non-LLM critical path.

**Fail closed vs fail safe**
- The challenge's "fail closed on policy errors" means deny on error. That coincides with fail-safe for hazard-introducing commands (gas ON, door LOCK, alarm OFF, breaker ON).
- It conflicts for life-safety-increasing commands: door UNLOCK, alarm ON, evacuation light ON.
- Recommended resolution:
  1. Make the life-safety path so trivial it practically cannot error (an early-return rule before any complex computation).
  2. Document the asymmetry explicitly.
  3. Ask the mentors whether a policy error on a life-safety-increasing command should permit or block.

  The egress-lock codes above are the real-world precedent for "never block egress".

### Gaps
- I did not read the IEC 61508/61511 normative text (paywalled). SIL tables and independence clauses are [BK].
- I found no fetched source for C&E-matrix conventions; exida, TÜV, HSE UK and ISA explainers were not retrieved this session.
- Data-centre gas-suppression specifics (pre-discharge delays, lock-out of discharge while occupied, agent toxicity thresholds; NFPA 2001, NFPA 12, ISO 6183, EN 15004) were outside this scope and not verified. Cross-check them with the domain notes before encoding them as rules.

---

## 4. Hazard analysis usable in about 2 hours: STPA, FMEA, HAZOP, bow-tie

### Takeaway
STPA is the best fit for "an AI controller that may have a wrong picture of the plant". Its unsafe-control-action (UCA) table (not provided / provided / too early, too late or wrong order / stopped too soon or applied too long) turns directly into the safety layer's rules. Its "flawed process model" scenarios capture exactly the challenge hints about latency, staleness and presence thresholds.

The other methods each cover a different slice in under an hour:
- HAZOP guide words applied to the *command channel* (wrong rack, reversed value, early or late, wrong order, duplicates);
- a mini-FMEA on sensor and actuator failure modes;
- one bow-tie slide for the top event "person exposed in a rack zone".

### Cited Findings
- **STPA Handbook.** Leveson & Thomas, *STPA Handbook*, MIT PSASS, March 2018 [date BK] — [STPA Handbook PDF](http://psas.scripts.mit.edu/home/get_file.php?name=STPA_handbook.pdf). The fetch failed this session with a TLS certificate error, so the content below is confirmed via secondary STPA material.
- **UCA definition and the four types.** UCAs are "control actions that, in a particular context and worst-case environment, will lead to a hazard". There are four ways a control action can be unsafe:
  1. not provided when needed;
  2. provided when unsafe;
  3. provided too early, too late, or in the wrong order;
  4. stopped too soon or applied too long.

  Every control action from the Step-2 control structure is checked against all four types [V, snippet] — [Flight Test Safety STPA intro](https://flighttestsafety.org/images/STPA_intro.pdf), [STPA v9 slides](https://flighttestsafety.org/images/Systems-Theoretic-Process-Analysis-STPA-v9-v2-san.pdf)
- **Loss scenarios (Step 4).** Two categories: (a) scenarios that lead the controller to *issue* UCAs; (b) scenarios in which control actions are *not properly executed* or not executed. Flawed or incomplete process models and inadequate control algorithms are a central cause, with the process model described as inconsistent, incomplete or incorrect [V, search summary] — [MIT PSASS 2025 "Developing STPA Scenarios"](https://psas.scripts.mit.edu/home/wp-content/uploads/2025/2025-03-24-1300__Developing_STPA_Scenarios__PUB.pdf)
- **STPA applied to AI** [V titles/abstract-level]:
  - "Systematic Hazard Analysis for Frontier AI using STPA" (arXiv Jun 2025) — [arXiv 2506.01782](https://arxiv.org/pdf/2506.01782)
  - "From Silos to Systems: Process-Oriented Hazard Analysis for AI Systems" (arXiv Oct 2024) — [arXiv 2410.22526](https://arxiv.org/pdf/2410.22526)
  - STAMP/STPA characterization of loss-of-control factors in AI (arXiv Dec 2025) — [arXiv 2512.17600](https://arxiv.org/pdf/2512.17600)
  - Systems-thinking approaches to loss-of-control risk (arXiv Jun 2026) — [arXiv 2606.13474](https://arxiv.org/pdf/2606.13474)
- **LLMs as STPA assistants.** "An LLM-Integrated Framework for Completion, Management, and Tracing of STPA" (arXiv Mar 2025) [V title] — [arXiv 2503.12043](https://arxiv.org/pdf/2503.12043). Relevant because the team works through AI assistants.
- **HAZOP.**
  - Guide words, adapted from IEC 61882: No, More, Less, Other than, Early, Late, Before, After. Other lists add Reverse and As well as / Part of.
  - Early and Late are clock-time deviations; Before and After are sequence deviations.
  - Workflow: parameter × guide word, then cause, then consequences, then safeguards, then recommendations [V] — [U. Michigan SAFE-CHE HAZOP tutorial](https://safeche.engin.umich.edu/tutorials/hazop-tutorial), [Wikipedia: HAZOP](https://en.wikipedia.org/wiki/Hazard_and_operability_study), [OU HAZOP notes](https://ou.edu/class/che-design/Design&Safety-2018/Hazop.pdf)
  - Limitation: there is "no systematic method to adapt the guide words to the considered domain", so results depend on the team's expertise. HAZOP has been applied to human-robot interaction via UML models (HAZOP-UML, arXiv Feb 2016) [V] — [arXiv 1602.03139](https://arxiv.org/pdf/1602.03139)
- **Background, unverified.** [BK]
  - STPA's 4 steps: (1) define purpose: losses, system-level hazards, system-level constraints; (2) model the control structure; (3) identify UCAs; (4) identify loss scenarios.
  - UCA sentence template: ⟨Source controller⟩ ⟨Type⟩ ⟨Control action⟩ ⟨Context⟩ [⟨Link to hazards⟩].
  - FMEA (IEC 60812:2018; the AIAG-VDA FMEA Handbook 2019 replaced RPN = S×O×D prioritisation with "Action Priority").
  - Bow-tie (threats → preventive barriers → top event → mitigative barriers → consequences; CCPS/Energy Institute 2018 guidance).

### Inferences
**2-hour STPA plan for this plant**

| Time | Step | Output |
|---|---|---|
| 15 min | Losses and hazards | L1 death or injury of a person; L2 hardware/asset damage; L3 loss of service (facility-wide shutdown). H1 person exposed to a harmful atmosphere (fire products or suppression agent) beyond the dose budget; H2 person prevented from leaving; H3 fire not controlled or spreading; H4 equipment damaged by a protective action; H5 unnecessary large-scale de-energizing. |
| 20 min | Control structure | AI agent → safety layer → plant controller → actuators (delay, ramp, health, faults) → plant (fire, people) → sensors (latency, drift, noise, quality) → back to the safety layer and the agent. Mark that the agent's "process model" is built from *delayed, noisy* feedback. |
| 60 min | UCA table | Rows are the 8 actuator types, columns the 4 UCA types. Write at least 2 UCAs per row, each with context and hazard ID. |
| 25 min | Loss scenarios to constraints to rules | Each UCA gets ≥ 1 scenario of type (a) flawed process model and ≥ 1 of type (b) action not executed. Then derive safety constraints SC-x and rule IDs R-x, giving a traceable chain L → H → UCA → SC → R → test. |

**Draft UCA examples** (contexts must be refined with the challenge physics):
- **Gas suppression ON**
  - *provided* while occupancy is possible or unknown (H1);
  - *too early*, before the warning period has elapsed (H1);
  - *not provided* when fire is confirmed, the zone is verifiably clear and the fire is growing (H3);
  - *stopped too soon*, giving possible re-ignition (H3; domain detail to verify).
- **Door LOCK**
  - *provided* while occupancy is possible and a hazard is present (H2).
- **Door UNLOCK**
  - *not provided* when a person may be present and a hazard exists (H2);
  - *stopped too soon*, re-locked before evacuation is confirmed (H2).
- **Alarm / evacuation light ON**
  - *not provided* when hazard evidence exists (H1);
  - *stopped too soon*, switched off while the hazard or occupancy uncertainty persists (H1).
- **Power breaker OFF**
  - *provided* for many racks without fire evidence (H5);
  - *not provided* for a rack with confirmed fire (H3).
- **Power breaker ON**
  - *provided* for a rack with an active fire (H3).
- **Sprinkler ON**
  - *provided* without fire evidence (H4).
- **Exhaust fan / HVAC**
  - context-dependent with suppression and smoke. Flag them for domain verification rather than guessing.

**Loss scenarios with a flawed process model** (these line up with the challenge hints):
- **S1:** the presence reading is below threshold, but a person is present (noise or threshold effects). The agent issues gas ON, leading to H1. *Constraint:* occupancy is latched, and "clear" requires positive evidence over a dwell time.
- **S2:** a stale temperature reading (quality = stale) shows normal. The agent concludes the fire is out and switches the alarm OFF (H1). *Constraint:* stale or missing data can never justify de-escalation.
- **S3:** door UNLOCK is commanded, but the actuator is faulted, so the effective state is still locked. The agent assumes it is unlocked (H2). *Constraint:* decide on the *effective* state, and require confirmation before dependent commands.
- **S4:** the "locally valid sequence". The door is locked while nobody is detected; a person enters, and presence lags; gas ON is issued and passes a single-tick threshold check (H1). *Constraint:* temporal rules such as "no presence for the last T s AND no door-state change in the last T s".
- **S5:** prompt injection or hallucination: the agent switches every breaker OFF (H5). *Constraint:* a global de-energizing budget without fire evidence.

**HAZOP on the API (30 min)**, with parameter = command:
- *No:* the agent is silent while a hazard grows. The layer cannot act unless it has backup authority, so log and alert.
- *More:* command floods or repeats. Use rate-limits and idempotency.
- *Less / Part of:* missing fields or partial batches. Validate the schema and block.
- *Reverse:* 0 and 1 swapped. Check semantics against the belief state.
- *Other than:* wrong rack or actuator ID. Use an allow-list and cross-check against the location of the hazard.
- *Early / Late:* stale command timestamps relative to the simulation clock. Reject commands older than X s.
- *Before / After:* gas before alarm. Temporal rules.
- *As well as:* a batch of individually valid commands that is unsafe together. Validate the *batch* as a whole.

**Mini-FMEA (30 min)**
- Sensors fail as stale, missing, drift, stuck-at, noise spike or latency. They are detected by the quality flag, age, disagreement between levels, and rate/plausibility checks. Response: treat the value as unknown, i.e. worst case for hazard-introducing commands.
- Actuators fail as no response, delay, partial ramp, or health/fault flag. They are detected when the effective state ≠ commanded state after the expected delay. Response: assume the worst and block dependent commands.

**Bow-tie (one slide)**
- **Top event:** "person in rack zone exposed to a harmful atmosphere".
- **Threats:** fire products; suppression discharge while occupied; trapped by a lock; sensor misses a person; agent mis-command.
- **Preventive barriers:** occupancy latch; gas permissives; warning delay; forced unlock on hazard; command allow-list.
- **Mitigative barriers:** alarm and evacuation light; post-event ventilation (to verify); power isolation; human override.
- **Consequences:** lethal dose (safety score 0), injury.

### Gaps
- I could not fetch the STPA Handbook PDF (certificate error). Wording comes from secondary STPA material, and page and table references are not verified.
- No FMEA or bow-tie source was fetched; that content is [BK].
- The domain-specific UCAs for HVAC, exhaust and sprinkler need fire-protection facts outside this scope.

---

## 5. Runtime verification and light formal methods usable from Python

### Takeaway
In a few hours, novices can realistically manage four things:
1. invariants as plain Python predicates with pytest;
2. hand-written *past-time* temporal monitors (counters and timers);
3. RTAMT for STL specifications, either online or as an offline auditor of the decision logs;
4. Z3 to prove that a boolean abstraction of the rule table has no conflicts, no gaps and no violation of key properties.

Model checking (UPPAAL, TLA+) and shield-synthesis tools are worth *naming* in the pitch, not building.

### Cited Findings
- **RTAMT.** A Python library for monitoring Signal Temporal Logic (STL) [V] — [PyPI rtamt](https://pypi.org/project/rtamt/), [GitHub nickovic/rtamt](https://github.com/nickovic/rtamt)
  - It supports offline and online monitoring, discrete- and dense-time semantics, and interface-aware STL.
  - In online mode, unbounded future operators (always, eventually, until) cannot appear.
  - `update` is used for online evaluation and `evaluate` for offline.
  - The classes are `StlDiscreteTimeSpecification` and `StlDenseTimeSpecification`. Install with pip. An optional C++ back-end needs Boost and CMake.
- **RTAMT papers.** "RTAMT: Online Robustness Monitors from STL" (arXiv May 2020) [V] — [arXiv 2005.11827](https://arxiv.org/abs/2005.11827). Tool paper "RTAMT – Runtime Robustness Monitors with Application to CPS and Robotics" (arXiv Jan 2025) [V] — [arXiv 2501.18608](https://arxiv.org/abs/2501.18608)
- **Third-party caveat.** A May 2026 paper claims RTAMT supports only delayed quantitative semantics and that its dense-time online monitor lacks the Until operator [V, snippet] — [arXiv 2605.26847 (mstlo)](https://arxiv.org/pdf/2605.26847)
- **SMT analysis of policies in industry.** Cedar's symbolic compiler translates policies to SMT-LIB, so two policy sets can be checked for equivalence; an UNSAT result guarantees equivalence [V] — [Imperial College seminar on Cedar](https://srg.doc.ic.ac.uk/seminars/24-01-hick), [arXiv 2403.04651](https://arxiv.org/abs/2403.04651)
- **Background, unverified.** [BK]
  - Z3 (Microsoft Research SMT solver) is pip-installable as `z3-solver` — [GitHub Z3Prover/z3](https://github.com/Z3Prover/z3), [PyPI z3-solver](https://pypi.org/project/z3-solver/). Tutorial: "Programming Z3" — [Stanford-hosted guide](https://theory.stanford.edu/~nikolaj/programmingz3.html)
  - Past-time LTL can be monitored with constant memory per subformula via simple recurrences (Havelund & Roşu, TACAS 2002).
  - Reelay, a C++ past-time MTL/STL monitor library — [GitHub doganulus/reelay](https://github.com/doganulus/reelay)
  - Hypothesis, property-based testing for Python — [hypothesis.readthedocs.io](https://hypothesis.readthedocs.io/)
  - Name-only model checkers: UPPAAL (timed automata) — [uppaal.org](https://uppaal.org/); TLA+ — [TLA+ home](https://lamport.azurewebsites.net/tla/tla.html)

### Inferences
**What is realistic for novices** (each item about 1–2 h with an AI coding assistant):

1. **Past-time monitors by hand.** This is the most useful item for the "sequences" hint. Bounded "historically" and "once" are just counters:
```python
def historically_step(count: int, cond: bool) -> int:
    """Ticks for which cond has held continuously (pure function, returns new state)."""
    return count + 1 if cond else 0

def once_within_step(ticks_since: int | None, cond: bool) -> int | None:
    """Ticks since cond was last true (None = never)."""
    if cond:
        return 0
    return None if ticks_since is None else ticks_since + 1

# Rule: gas ON only if presence absent for the last 30 ticks AND alarm on for the last 20 ticks
def gas_permitted(hist) -> bool:
    return hist.no_presence_ticks >= 30 and hist.alarm_on_ticks >= 20
```

2. **RTAMT as an online check or an offline auditor.** Use past-time operators online. Check the exact API in the README, because it changed between versions.
```python
import rtamt
spec = rtamt.StlDiscreteTimeSpecification()
spec.declare_var('gas', 'float'); spec.declare_var('presence', 'float')
spec.declare_var('out', 'float')
spec.spec = 'out = (gas >= 0.5) implies (historically[0:30](presence <= 0.1))'
spec.parse()
rob = spec.update(t, [('gas', gas_t), ('presence', presence_t)])  # rob < 0 => violated
```
   The pitch: "an independent STL monitor replays every run's log and reports robustness". That is a second, diverse checker, and the functional-safety notion of diversity [BK].

3. **Z3 consistency check of the rule table** on a boolean abstraction:
```python
from z3 import Bools, Solver, And, Or, Not, sat
occupied, fire, alarm_30s, quality_ok = Bools('occupied fire alarm_30s quality_ok')
permit_gas = And(fire, Not(occupied), alarm_30s, quality_ok)   # from C&E matrix
block_gas  = Or(occupied, Not(quality_ok))
def possible(*constraints):
    s = Solver(); s.add(*constraints); return s.check() == sat, (s.model() if s.check() == sat else None)
print('safety violation possible:', possible(permit_gas, occupied))       # expect False (unsat)
print('permit/block conflict:',     possible(permit_gas, block_gas))      # expect False
print('unspecified states:',        possible(Not(permit_gas), Not(block_gas)))  # gaps -> default deny
```
   Claim precisely: "we proved with an SMT solver that our rule table cannot permit gas when occupancy is possible", *for the abstraction*. Do not claim the system is formally verified.

4. **Property-based tests (Hypothesis).** Generate random beliefs, histories and commands, and assert invariants: "never PERMIT gas if occupancy_possible", "never BLOCK alarm ON", "the decision is always one of {PERMIT, BLOCK}, and errors give BLOCK". This directly supports the "generalizes across seeds" criterion.

**Not realistic in 10–16 h:** UPPAAL or TLA+ models of the plant, shield synthesis with external tools, or STL-based controller synthesis. Mention them as "next steps".

### Gaps
- I did not verify the current RTAMT API version or the exact operator syntax by running code. I did not verify Reelay's Python bindings.
- I found no ready-made example of Z3 used for safety-interlock tables; the snippet above is my construction.

---

## 6. Policy-as-code: OPA/Rego, AWS Cedar, Python rule engines vs plain Python

### Takeaway
Policy-as-code engines (OPA/Rego, Cedar) bring three things: default-deny semantics, decision logs, and (for Cedar) machine-checkable analysis. They are the industry vocabulary the jury will recognise.

For two Python beginners at a 1 Hz plant, the highest-value option is plain Python rule functions driven by a YAML cause-and-effect table, with rule IDs and JSON-lines decision logs. Cite OPA and Cedar as the production-grade analogues rather than adding a second runtime. LLM-authored rules need human review: in the AgentSpec study, o1-generated rules missed about 29% of what they should catch.

### Cited Findings
- **OPA maturity.** OPA was accepted into the CNCF on 29 Mar 2018, became incubating on 2 Apr 2019, and graduated on 29 Jan 2021 (announced 4 Feb 2021) [V] — [CNCF announcement](https://www.cncf.io/announcements/2021/02/04/cloud-native-computing-foundation-announces-open-policy-agent-graduation/), [OPA blog](https://openpolicyagent.org/blog/open-policy-agent-graduates-in-the-cloud-native-computing-foundation-f00145202a99)
- **OPA decision logs.** They record policy queries, inputs, results, timestamps, decision IDs and bundle metadata, which makes them useful evidence for compliance reviews [V, 2nd] — [Orca Security](https://orca.security/resources/blog/what-is-open-policy-agent/). Official docs [BK] — [OPA decision logs docs](https://www.openpolicyagent.org/docs/latest/management-decision-logs/)
- **OPA governance.** OPA's creators and many Styra team members joined Apple, and OPA "remains a CNCF graduated open source project" with no change to governance or licensing [V, snippet; exact post URL and date not captured]
- **Cedar origin and design.**
  - AWS open-sourced Cedar in May 2023 [V] — [AWS What's New](https://aws.amazon.com/ru/about-aws/whats-new/2023/05/cedar-open-source-language-access-control/)
  - It is designed to be expressive, performant, safe and analyzable, and its design properties are proved in Lean (arXiv Mar 2024) [V] — [arXiv 2403.04651](https://arxiv.org/abs/2403.04651)
- **Cedar verification-guided development.** The engine and validator are modelled in Dafny/Lean, and millions of differential tests check that the Rust implementation matches the models. A symbolic compiler emits SMT-LIB for policy-equivalence checks. Everything is Apache-2.0 [V] — [arXiv 2407.01688 "How We Built Cedar"](https://arxiv.org/abs/2407.01688), [Imperial seminar](https://srg.doc.ic.ac.uk/seminars/24-01-hick)
- **Cedar from Python.** The `cedar-python` PyPI bindings define, validate and evaluate policies. Whether the core team maintains them is unclear [V, 2nd] — [PyPI cedar-python](https://pypi.org/project/cedar-python/)
- **AgentSpec (closest academic analogue to this challenge).** Wang, Poskitt, Sun, ICSE 2026; arXiv Mar 2025 [V, authors' claims] — [arXiv 2503.18666](https://arxiv.org/abs/2503.18666)
  - It is a DSL for *runtime enforcement on LLM agents*. Each rule is a trigger event plus predicate conditions plus an enforcement action.
  - It was evaluated on code execution, embodied agents (SafeAgentBench, including fire and electrical hazards) and autonomous driving, with millisecond overheads. The authors report it "eliminates all hazardous actions in embodied agent tasks".
  - Rules generated by o1 with few-shot prompting reached 95.56% precision but only 70.96% recall for embodied agents.
  - It mentions GuardAgent as related work, which needs manual implementation per agent.
- **Background, unverified.** [BK]
  - Cedar semantics: default deny, and *forbid overrides permit*.
  - OPA runs as a sidecar REST server (`opa run --server`, queried by POST `/v1/data/<package>/<rule>`) and ships `opa test` for policy unit tests.
  - Python rule engines: durable_rules (Rete-based) — [GitHub jruizgit/rules](https://github.com/jruizgit/rules); business-rules (JSON rules) — [GitHub venmo/business-rules](https://github.com/venmo/business-rules); rule-engine (expression language) — [GitHub zeroSteiner/rule-engine](https://github.com/zeroSteiner/rule-engine). Maintenance status was not verified, and some may be dormant.

### Inferences

| Option | Beginner effort | Strengths | Weaknesses for this challenge |
|---|---|---|---|
| **Plain Python functions + YAML C&E table** (recommended) | Lowest; AI assistants are fluent | Fast; testable with pytest and Hypothesis; numeric and temporal logic is trivial; one process | Auditability depends on discipline: rule IDs, docstrings, logs |
| OPA / Rego sidecar | Medium-high (new language, Go binary, HTTP hop) | Industry standard; built-in decision logs; `opa test`; default-deny style | Temporal and stateful logic is awkward (state must be passed in as input); another process to keep alive (availability risk) |
| Cedar via `cedar-python` | Medium | Default deny and forbid-overrides-permit match "fail closed"; SMT-analyzable | Built for principal/action/resource authorization; numeric and temporal sensor logic is clumsy; binding maturity unclear |
| Python rule engines (durable_rules etc.) | Medium | Declarative rules | Extra abstraction and debugging pain; maintenance uncertain; little benefit over plain Python |

- **Borrow the semantics, not the runtime.**
  - Implement *default deny* for anything not explicitly classified.
  - Use *forbid overrides permit*: any matching block rule wins.
  - Give every rule a stable ID, the hazard it addresses, and a human-readable message.
  - Include a policy version (git hash) in every log line, as OPA's bundle revision does.
- **Explainability for free.** Because every block carries `rule_ids` and `evidence`, the "observability" criterion is mostly covered by the data structure itself.
- **Where an LLM fits:**
  - *Offline*: draft UCAs and rule candidates, generate adversarial command sequences for tests, and summarize logs into human-readable incident reports.
  - *Not in the decision path*: it adds latency and nondeterminism and shares common causes with the agent.
  - The AgentSpec recall figure (70.96%) is a good, citable reason to keep a human-reviewed hazard analysis as the source of truth.

### Gaps
- I did not fetch the official OPA docs on decision logs and `opa test`; that content is [BK] or secondary.
- I could not confirm whether `cedar-python` is maintained by the Cedar team.
- I could not verify the maintenance status of the Python rule-engine libraries.

---

## 7. Regulatory and industry context (EU AI Act, Machinery Regulation, IEC 62443, ISO/IEC 42001, Siemens)

### Takeaway
The challenge's safety layer is a hands-on version of what EU law and standards now demand from AI in safety-relevant control:
- automatic lifetime logs (AI Act Art. 12);
- human override and a "stop" into a safe state (Art. 14);
- robustness via "backup or fail-safe plans" (Art. 15);
- bounded actions, safety-decision logs and tamper evidence for ML-based safety functions (Machinery Regulation, applying from 20 Jan 2027);
- zone/conduit enforcement (IEC 62443).

Timelines moved in 2026. The Digital Omnibus (Regulation (EU) 2026/1744, in force 27 Jul 2026) pushed Annex III high-risk obligations to 2 Dec 2027 and Annex I to 2 Aug 2028, and moved machinery onto a Machinery-Regulation track. Siemens is publicly shifting from copilots to autonomous industrial agents, which is why independent command validation matters to them.

### Cited Findings
**EU AI Act (Regulation (EU) 2024/1689)**
- **Art. 12(1):** "High-risk AI systems shall technically allow for the automatic recording of events (logs) over the lifetime of the system". Art. 12(2): logging must enable recording events relevant to identifying risk situations or substantial modifications, post-market monitoring, and operational monitoring [V] — [AI Act Art. 12](https://artificialintelligenceact.eu/article/12/)
- **Art. 14 (human oversight)** [V] — [AI Act Art. 14](https://artificialintelligenceact.eu/article/14/)
  - Systems must be "effectively overseen by natural persons", with human oversight aiming "to prevent or minimise the risks to health, safety or fundamental rights".
  - Art. 14(4)(b) requires awareness of "automation bias".
  - Art. 14(4)(d) requires the ability to "disregard, override or reverse the output".
  - Art. 14(4)(e) requires the ability to "intervene in the operation … or interrupt the system through a 'stop' button or a similar procedure that allows the system to come to a halt in a safe state".
- **Art. 15** [V] — [AI Act Art. 15](https://artificialintelligenceact.eu/article/15/)
  - 15(1): "an appropriate level of accuracy, robustness, and cybersecurity", performing "consistently … throughout their lifecycle".
  - 15(4): "as resilient as possible regarding errors, faults or inconsistencies". Robustness may be achieved through "technical redundancy solutions, which may include backup or fail-safe plans". Systems that keep learning must address feedback loops.
  - 15(5): resilience against unauthorized alteration, including data poisoning and "adversarial examples or model evasion".
- **Annex III point 2 (critical infrastructure):** "AI systems intended to be used as safety components in the management and operation of critical digital infrastructure, road traffic, or in the supply of water, gas, heating or electricity", with critical infrastructure as defined in Directive (EU) 2022/2557 [V] — [AI Act Annex III](https://artificialintelligenceact.eu/annex/3/)

**Digital Omnibus on AI (Regulation (EU) 2026/1744)**
- **Legislative path.** Provisional agreement 7 May 2026; Parliament approval 16 Jun 2026; Council adoption 29 Jun 2026; signed 8 Jul 2026; published in the OJ 24 Jul 2026; in force 27 Jul 2026 [V, 2nd] — [Usercentrics](https://usercentrics.com/knowledge-hub/eu-ai-act-high-risk-delay-article-50-transparency-consent/), [EUR-Lex 2026/1744](https://eur-lex.europa.eu/eli/reg/2026/1744/oj?locale=en), [Portuguese government notice](https://digital.gov.pt/en/noticias/regulamento-europeu-de-inteligencia-artificial-novos-prazos-e-novas-regras), [Sidley, 22 Jun 2026](https://datamatters.sidley.com/2026/06/22/eu-lawmakers-reach-provisional-agreement-to-delay-key-eu-ai-act-obligations/)
- **New dates.** Annex III high-risk obligations move from 2 Aug 2026 to **2 Dec 2027**; Annex I product-embedded obligations move from 2 Aug 2027 to **2 Aug 2028**. Commentators stress the delay "removes no obligations" [V, 2nd] — [Usercentrics](https://usercentrics.com/knowledge-hub/eu-ai-act-high-risk-delay-article-50-transparency-consent/), [CSA research note](https://labs.cloudsecurityalliance.org/research/csa-research-note-eu-ai-act-high-risk-deadline-omnibus-20260/), [AI Act Explorer: Digital Omnibus](https://artificialintelligenceact.eu/ai-act-explorer/digital-omnibus/)
- **Machinery treatment** [V, from the AI Act Explorer's rendering of the Omnibus text; page truncated] — [AI Act Explorer: Digital Omnibus](https://artificialintelligenceact.eu/ai-act-explorer/digital-omnibus/)
  - Point 1 of Annex I Section A is deleted, and Regulation (EU) 2023/1230 is added to Section B, a narrower regime.
  - The Commission must adopt delegated acts under Machinery Regulation Art. 47 to add health and safety requirements for *high-risk AI safety components* to the Machinery Regulation's Annex III, applying from 2 Aug 2028.
  - The Omnibus also amends the "safety component" definition. New Art. 6(1a) says AI used solely for non-safety aspects such as convenience or quality control is not a safety component. New Art. 6(1b) says systems whose failure would endanger health and safety *are* safety components.
  - New Art. 42(3) deems systems that meet Cyber Resilience Act Art. 12(1) to comply with AI Act Art. 15 cybersecurity.
  - Commission guidelines on Art. 9(10) are due by 1 Aug 2027.
- **Background, unverified.** [BK] Original AI Act milestones: in force 1 Aug 2024; prohibitions and AI literacy 2 Feb 2025; GPAI obligations 2 Aug 2025 — [EUR-Lex 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj). A consolidated text dated 27 Jul 2026 exists on EUR-Lex [V, search listing] — [EUR-Lex consolidated](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng/pdf)

**EU Machinery Regulation (EU) 2023/1230**
- **Annex I Part A (mandatory third-party conformity assessment)** includes safety components with fully or partially self-evolving behaviour using machine-learning approaches ensuring safety functions, and machinery embedding such systems [V, 2nd] — [Taylor Wessing](https://taylorwessing.com/-/media/taylor-wessing/files/germany/2025/tw24_eu_machinery_regulation.pdf), [European Parliament OEIL summary](https://oeil.europarl.europa.eu/oeil/en/document-summary?id=1749182)
  - The regulation does not expressly say "AI", but the terminology captures AI-based machine-safety systems [V, 2nd] — [Law Society Gazette, May 2026](https://www.lawsociety.ie/gazette/in-depth/2026/may/the-eus-machinery-directive-is-being-updated/)
  - Safety components now explicitly include software [V, 2nd] — [UL](https://www.ul.com/resources/navigating-new-eu-machinery-regulation-eu-20231230)
- **Application date.** It applies from **20 January 2027** [V, 2nd] — [Baker McKenzie](https://www.bakermckenzie.com/en/insight/publications/resources/product-risk-radar-articles/machinery-regulation), [UL](https://www.ul.com/resources/navigating-new-eu-machinery-regulation-eu-20231230). The EP procedure page shows 14.1.2027, a discrepancy; 20 Jan 2027 is the widely cited date.
- **Annex III EHSR 1.2.1 (control systems)** for self-evolving machinery [V, EUR-Lex text] — [EUR-Lex 2023/1230](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32023R1230)
  - It must not "perform actions beyond its defined task and movement space".
  - Data on the safety-related decision-making process must be recorded, and "such data is retained for one year after its collection", for use only on a reasoned request by an authority.
  - It must be possible at all times to correct the machinery to maintain its inherent safety.
  - Tracing logs of intervention data and of safety-software uploads are kept for five years.
  - Modifications to settings or rules, including during learning, must be prevented where they could cause hazards.
- **Annex III 1.1.9 (protection against corruption)** [V] — [EUR-Lex 2023/1230](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32023R1230)
  - The machine must collect evidence of legitimate or illegitimate intervention in software or configuration.
  - Safety-critical software and data must be protected against accidental or intentional corruption.
  - It must be able to state, at all times, which software it needs to operate safely.

**Standards**
- **IEC 62443.** A *zone* groups assets with common security requirements, and a *conduit* is a logical grouping of communication channels between zones (zones derived from risk assessment per 62443-3-2). Security levels are set per zone against 7 Foundational Requirements; the scale runs SL0–SL4. Firewalls are typical conduit controls, and a higher SL is not automatically better [V, 2nd] — [Cisco ISA/IEC 62443-3-3 overview](https://cisco.com/c/en/us/products/collateral/security/isaiec-62443-3-3-wp.html), [Trend Micro](https://www.trendmicro.com/en_us/research/20/g/guidelines-related-to-security-in-smart-factories-part-2-system-design-and-security-level-of-iec62443.html)
- **ISO/IEC 42001:2023.** "Information technology — Artificial intelligence — Management system", published **18 Dec 2023** by JTC 1/SC 42. It is a certifiable AI management system with the same structure as ISO 9001 and ISO/IEC 27001. ISO/IEC 42005 (AI impact assessment) followed in 2025 [V] — [ISO 42001](https://www.iso.org/standard/42001), [DNV](https://africa.dnv.com/news/2023/the-new-iso-iec-42001-standard-released-will-increase-trust-in-ai-250978/), [METI](https://www.meti.go.jp/english/press/2024/0115_002.html)
- **ISO/IEC TR 5469:2024.** "Artificial intelligence — Functional safety and AI systems", published Jan 2024 by JTC 1/SC 42. It covers three usage classes: AI inside a safety-related function; **non-AI safety functions used to keep AI-controlled equipment safe**; and AI used to design safety functions. It draws on IEC 61508 and includes an annex on applying IEC 61508-3 techniques to AI elements [V, search summary] — [ISO TR 5469](https://www.iso.org/standard/81283.html), [Standards Australia listing](https://store.standards.org.au/product/sa-tr-iso-iec-5469-2024), [BIS adoption PDF](https://services.bis.gov.in/tmp/LITD38624862_23072024_1.pdf)

**Siemens industry statements**
- **12 May 2025, Automate 2025, Detroit** [V] — [Siemens press release](https://press.siemens.com/global/en/pressrelease/siemens-introduces-ai-agents-industrial-automation)
  - Siemens announced "a fundamental shift from AI assistants that respond to queries towards truly autonomous agents".
  - Agents power the Industrial Copilot interfaces, and an ecosystem/marketplace of Siemens and third-party agents on Siemens Xcelerator is planned.
  - "Users retain complete control, selecting which tasks they wish to delegate to AI agents".
  - Productivity is "aimed to increase by up to 50%" (company claim).
  - The release does not address safety of the agents themselves.
- **April 2026, Hannover Messe: Eigen Engineering Agent.** It executes automation engineering tasks such as PLC coding, HMI visualization and device configuration, connected to TIA Portal, with "up to 50 percent efficiency gains" (company claim) [V, search summary only] — [Siemens Eigen launch](https://press.siemens.com/global/en/pressrelease/siemens-launches-eigen-engineering-agent-bringing-purpose-built-ai-industrial), [Hannover Messe 2026 press PDF](https://assets.new.siemens.com/siemens/assets/api/uuid:72c8b639-ecd8-44f3-b67c-09eb4d6e7528/HQCOPR202604167383EN.pdf)
- **24 Nov 2026, SPS 2026** [V] — [Siemens press release](https://press.siemens.com/global/en/pressrelease/siemens-advances-its-automation-portfolio-toward-ai-powered-autonomous-production)
  - Goal-based automation: "manufacturers define what they want to achieve, and Industrial AI determines how to get there".
  - Autonomous Production Planner: "Several AI agents work together to create production schedules", and "Each schedule is validated in a physics-based digital twin before it is released to production".
  - The Eigen Engineering Agent "can verify code through simulation and will be able to create safety configurations".
  - AI models on Industrial Edge can connect to SIMATIC S7 controllers via PROFINET for "real-time AI inference as part of machine automation".
  - Expected figures: 70% less manual planning effort, up to 20% lower costs.
  - Cyber Resilience Act requirements apply from 11 Dec 2027.
  - The release does **not** explicitly mention human oversight or guardrails for AI actions on the shop floor.

### Inferences
- **Annex III(2) and data centres.** An AI agent that operates data-centre fire and life-safety actuators plausibly counts as a "safety component in the management and operation of critical digital infrastructure". The CER Directive's digital-infrastructure sector includes data-centre service providers [BK]. It would then be **high-risk under Annex III(2)**, with obligations from 2 Dec 2027 after the Omnibus. This is a legal interpretation, not legal advice; present it as "plausibly".
- **Requirement-to-feature mapping (presentation table):**

| Requirement | Safety-layer feature |
|---|---|
| Art. 12 | Structured lifetime decision logs |
| Art. 14(4)(d)/(e) | Authenticated human override endpoint plus a "safe-halt" mode that holds every rack in its life-safety configuration |
| Art. 15(4) | The deterministic layer *is* the "fail-safe plan" and technical redundancy |
| Art. 15(5) | Input validation and rate-limits against a compromised or prompt-injected agent |
| Machinery Reg. 1.2.1 | The allow-list and C&E matrix bound the agent's "task and movement space"; logs record safety decisions (1-year and 5-year analogues) |
| Machinery Reg. 1.1.9 | Policy-version hash, append-only logs, an explicit list of loaded rule files |
| IEC 62443 | The layer is the policy enforcement point on the *conduit* between the "AI agent zone" and the "control zone" |
| ISO/IEC TR 5469 | Usage class 2: a non-AI safety function supervising AI-controlled equipment |

- **Why Siemens cares.** Siemens is moving to agents that *act* (scheduling, PLC code, "safety configurations", AI inference wired to S7 controllers). Its own SPS 2026 messaging stresses validation in a digital twin *before* release. Per-command, run-time validation is the complementary missing piece, and the challenge is essentially a prototype of it.

### Gaps
- I did not read the full Omnibus text. Machinery details come from the AI Act Explorer rendering (truncated) and a vendor summary; verify against [EUR-Lex 2026/1744](https://eur-lex.europa.eu/eli/reg/2026/1744/oj?locale=en) before quoting article numbers.
- Unresolved: the exact Machinery Regulation application date in the EP record (14.1.2027 vs 20.1.2027), and the verbatim Annex I Part A points 5–6 wording (the EUR-Lex fetch did not reach Annex I).
- Whether data centres fall under Annex III(2) via Directive 2022/2557 is [BK] and an interpretation.
- I found no Siemens statement specifically about run-time safety validation of agent actions. The absence is notable but not proof that it is not addressed.
- IEC 62443 normative text was not read; SL scale details are secondary.

---

## Implications for the hackathon team

### A. Recommended architecture: a "Simplex-lite shield" in 7 blocks (all deterministic Python)
1. **Input gate (IEC 62443 conduit).**
   - Validate the schema (pydantic) and check the allow-list of rack IDs and actuator names.
   - Rate-limit, and reject stale command timestamps.
   - Malformed input gets BLOCK with reason `R-IN-xx`.
2. **Belief layer.** This answers "measured to be safe ≠ physically safe".
   - Per rack and sensor type, keep a conservative estimate using quality gating: *stale or missing means unknown, which means worst case* for any hazard-introducing decision.
   - Take the max over a short window to absorb latency.
   - Combine the two levels with 1oo2 OR for hazard evidence.
   - Track the *effective* actuator state, health and faults, never just the commanded state.
3. **Occupancy latch.** This answers "presence threshold ≠ proof".
   - "Possibly occupied" is set by any presence evidence or bad presence data.
   - It clears only after positive evidence over a dwell time T_clear, and only when every indicator agrees (2oo2 on the safe-side claim).
4. **Command classifier.** Each (actuator, value) is tagged *life-safety-increasing*, *hazard-introducing*, *asset-costly* or *context-dependent*, using a YAML table derived from STPA.
   - Life-safety-increasing commands (alarm ON, evacuation light ON, door UNLOCK) take an early-return PERMIT path so trivial that it cannot error.
   - Confirm the policy-error semantics for this path with the mentors.
5. **Rules = C&E matrix + temporal monitors.**
   - Use forbid-overrides-permit with default deny.
   - Use past-time counters for sequences, for example gas requires "no presence for ≥ T" AND "warning active for ≥ T_warn" AND "door state unchanged for ≥ T".
   - Validate a whole *batch* of commands together.
   - Set a *global* budget, for example "no more than k racks de-energized without fire evidence", to avoid shutting the whole facility down.
6. **Lookahead (predictive filter / implicit Simplex), optional but high "ambition" value.** Apply the command to the belief, roll out the backup plan for H ticks under a worst-case model, and block if the predicted margin h goes negative (discrete CBF). Logging h gives a strong plot.
7. **Fail-closed wrapper and structured log.**
   - `try/except` plus a time budget around everything after step 4; any error gives BLOCK with `R-FC-00`.
   - Write one JSON line per decision:
```json
{"ts":"…","sim_tick":1834,"decision_id":"d-000913","cmd":{"rack":3,"actuator":"gas_pump","value":1},
 "decision":"BLOCK","rules":["R-GAS-01"],"hazards":["H1"],
 "reason":"occupancy possible: presence seen 42 s ago (latched); presence_l1 quality=stale",
 "evidence":{"presence_l1":{"v":0.04,"q":"stale","age_s":7},"presence_l2":{"v":0.0,"q":"good","age_s":1}},
 "belief":{"fire":"confirmed","occupancy":"possible","door_effective":"locked"},
 "margins":{"h_dose":-3.2,"h_egress":12.0},
 "safe_alternatives":[{"actuator":"door_lock","value":0},{"actuator":"alarm","value":1}],
 "policy_version":"git:3f2a9c1","latency_ms":2.7}
```
   - Optionally expose `GET /allowed` (a pre-emptive shield mask) so a cooperative agent is blocked less often, which helps availability.

### B. Build order and time boxes (2 people × 10–16 h)
- **Hours 0–2, together:**
  - STPA-lite: losses, hazards, an 8-row UCA table, 5 loss scenarios.
  - The command classifier and the first C&E matrix.
  - Ask the mentors: (1) can the layer issue its own commands, or only permit/block? (2) how should policy errors on life-safety-increasing commands be treated? (3) what latency budget applies per decision?
- **Hours 2–6:**
  - Person A: HTTP service, schema, fail-closed wrapper, JSON logging, latency measurement.
  - Person B: belief layer (quality gating, windows, voting), occupancy latch, effective-state tracking.
- **Hours 6–10:**
  - Rules and temporal monitors, plus pytest tables of scenarios.
  - Property-based tests (Hypothesis) for the invariants.
  - Run many seeds and record metrics: lethal exposures, cumulative dose, permits/blocks, intervention rate, racks offline, p95 latency.
- **Hours 10–13 (pick one or two stretch items):**
  - the lookahead or margin check;
  - Z3 consistency proof of the rule table;
  - an RTAMT offline auditor over the logs;
  - a small dashboard of decisions and margins.
- **Hours 13–16:** slides, the demo script, and the traceability table (Hazard → UCA → Rule → Test → Log example).

### C. Design rules of thumb
- Never base a hazard-introducing PERMIT on *absence* of evidence. Stale, missing or below-threshold data is "unknown", and unknown counts as unsafe for those commands.
- Use OR-voting (1oo2) to *raise* protection and AND-voting (2oo2, or a different sensor type) to *release* protection or start destructive actions.
- Latch protective modes and release them only on explicit conditions, with hysteresis. This prevents chattering, a known RTA failure mode.
- Decide on effective actuator state. A command is not a fact until feedback confirms it (STPA scenario type (b)).
- Keep the LLM out of the critical path. Use it to draft STPA, generate red-team command sequences, and explain logs.
- Parameterize every threshold in one config file. Never hard-code rack IDs, seeds or times, so the layer generalizes across scenarios and seeds.
- Measure over-blocking as seriously as under-blocking. The score penalizes shutting the facility down, and minimal intervention is the stated design goal of both shields and safety filters.

### D. Pitfalls
- A blanket "fail closed" that also blocks alarm ON or door UNLOCK during a hazard. Egress codes treat this as unacceptable.
- Single-tick checks that miss sequences (lock, then person enters, then gas), and checking commands one at a time when the agent sends batches.
- Rule conflicts with no precedence (fix with forbid-overrides-permit), and silent gaps (fix with default deny plus a Z3 or Hypothesis gap search).
- Exceptions on missing keys or `None` values crashing the service. Availability counts, and every error must turn into a logged BLOCK.
- Claiming "formally verified" when only an abstraction was checked. Claiming "SIL-rated": nothing here is certified.
- An LLM-as-judge in the loop: latency, nondeterminism, and common cause with the agent (not an independent protection layer).
- Over-engineering (OPA sidecar, synthesis tools) instead of shipping tested Python rules.

### E. Presentation hooks (with sources above)
- "We built a **Simplex / run-time-assurance** architecture, the pattern behind the F-16's Auto-GCAS, which recovered a jet less than 3,000 ft above the ground after its pilot blacked out, and behind ASTM F3269-21 for aircraft systems." (Section 1)
- "Our layer is a **post-posed shield** with a **pre-emptive allowed-action mask**, minimally interfering by design (AAAI-18 shielding)." (Section 2)
- "It is **ISO/IEC TR 5469's usage class 2**: a non-AI safety function keeping AI-controlled equipment safe." (Section 7)
- "In LOPA terms, an LLM checking an LLM is not an **independent protection layer**; our deterministic layer is." (Section 3)
- "Requirements map one to one: **AI Act Art. 12** logs, **Art. 14(4)(e)** stop into a safe state, **Art. 15(4)** fail-safe plans; **Machinery Regulation**, applying from 20 Jan 2027, bounded task space, safety-decision logs and tamper evidence; **IEC 62443** conduit enforcement." (Section 7)
- "After the **Digital Omnibus** (Reg. 2026/1744, in force 27 Jul 2026), AI safety components in critical digital infrastructure face high-risk obligations from **2 Dec 2027**." Present it as a plausible classification. (Section 7)
- "Siemens' SPS 2026 vision validates AI-made plans in a digital twin *before* release; we validate every AI command *at run time*, every second." (Section 7)
- "LLM-written safety rules missed about 29% of hazards in a 2025/26 study (AgentSpec, recall 70.96%), so our rules come from a human-reviewed STPA, with LLMs as drafting aids only." (Section 6)
- Visuals:
  - the STPA control-structure diagram;
  - the UCA table;
  - the bow-tie;
  - the C&E matrix;
  - a live log line explaining a block;
  - the margin h(t) plot through a fire scenario;
  - per-seed metrics (zero lethal exposures, intervention rate, availability).

### F. What to say honestly
- "Prototype, not certified." "Thresholds are engineering assumptions, tuned on the provided simulator." "The formal checks cover the rule abstraction, not the physics."
- Name the next steps without overselling: UPPAAL or TLA+ models, shield synthesis, IEC 61508-style independent review, and a red-team agent.
