# Testing, evaluation, assurance and observability for an AI-plant safety layer (and how to present the evidence)

Conventions: every bullet under "Cited Findings" has a source; "[NF]" = canonical URL given from background knowledge, NOT fetched/verified in this session (check before quoting). "Inferences" are my interpretation, not sourced fact. Research date: 28 Nov 2026.

---

## 1. Simulation-based testing and falsification (scenario-based testing, falsification tools, seed sweeps, fault injection, metrics)

### Takeaway
Safety-critical autonomy practice says you cannot prove safety by running "enough" random simulations (RAND), so you (a) organise tests around a scenario catalogue (ISO 34502; SOTIF's known/unknown × safe/unsafe framing), (b) actively search for failures with a quantitative margin ("robustness") as the objective (S-TaLiRo, Breach, VerifAI/Scenic, PSY-TaLiRo/RTAMT), and (c) report worst-case and all-trials metrics instead of averages (pass^k). For a beginner team, a Python seed-sweep harness + sensor/actuator fault injectors + a "dose margin" metric + a simple random/greedy search for the worst seed reproduces the essence in a few hours; the academic tools serve as citations, and the team doesn't need to install them.

### Cited Findings
**Scenario-based testing standards**
- ISO 21448 (SOTIF) sorts scenarios on two axes, known/unknown × safe/unsafe. Its aim is to shrink the "unknown-unsafe" set. It gives no method or metric for sizing the hazardous-scenario set, but it suggests 16 methods for evaluating residual risk. Finding unknown-unsafe scenarios is still an open challenge (systematic literature review, Aug 2023). Source: [arXiv 2308.02273](https://arxiv.org/pdf/2308.02273)
- ISO 34502:2022 ("Test scenarios for automated driving systems — Scenario based safety evaluation framework"):
  - It applies to limited-access highways and excludes misuse, HMI and cybersecurity.
  - Its process: derive critical scenarios from risk factors (e.g., relative speed and distance), run safety tests, check the results against targets, and loop back if a target is missed.
  - Annex K covers constrained random testing to find *unknown* critical scenarios.
  - Sources: [ISO page](https://www.iso.org/standard/78951.html); [ISO 34502 sample PDF](https://cdn.standards.iteh.ai/samples/78951/aaa4e667f3d942f7a502044361312a2f/ISO-34502-2022.pdf); [METI press release, 16 Nov 2022](https://www.meti.go.jp/english/press/2022/1116_003.html)
- Siemens' own Simcenter markets a patented "Critical Scenario Creation" framework (as a service) for building confidence in autonomous vehicle systems. This is vendor marketing, but it is a useful hook for Siemens judges. Source: [Siemens Simcenter blog](https://blogs.sw.siemens.com/simcenter/establish-confidence-in-autonomous-vehicle-systems-with-patented-critical-scenario-creation-framework-as-a-service/)

**Why sampling alone is not enough (presentation-worthy)**
- RAND "Driving to Safety" (Kalra & Paddock, Apr 2016):
  - Proving AV safety on fatalities and injuries by driving alone would take hundreds of millions to hundreds of billions of miles. Existing fleets would need tens to hundreds of years to drive that far.
  - The human benchmark is about 1 fatality per 100 million miles.
  - The authors recommend accelerated testing, virtual testing and simulators, mathematical modelling, scenario testing and pilot studies.
  - Source: [RAND RR1478](https://www.rand.org/pubs/research_reports/RR1478.html)

**Falsification / search-based testing tools (state of the art)**
- S-TaLiRo is a MATLAB toolbox for falsifying temporal-logic specifications of hybrid systems, released under GPL-3 (TACAS 2011). Source: [S-TaLiRo TACAS'11 paper](https://home.cs.colorado.edu/~srirams/papers/sTaliro-tacas11.pdf)
- Breach is a MATLAB toolbox for test generation, monitoring and optimisation-based falsification of hybrid systems, under a BSD licence. Sources: [ARCH-COMP 2019 falsification report](https://www.sosy-lab.org/research/pub/2019-ARCH.Category_Report_Falsification.pdf); [black-box safety validation survey, arXiv 2005.02979](https://arxiv.org/pdf/2005.02979)
- In the 2019 ARCH-COMP falsification competition, the participating tools were S-TaLiRo, Breach, FalStar and falsify. Later editions added tools such as ARIsTEO and zlscheck, and ran S-TaLiRo with the Bayesian-optimisation algorithm SOAR. Sources: [ARCH-COMP 2019 report](https://www.sosy-lab.org/research/pub/2019-ARCH.Category_Report_Falsification.pdf); [ARCH-COMP proceedings on EasyChair](https://easychair.org/publications/open/ps5t). I could not match each later-edition detail to a specific EasyChair report.
- PSY-TaLiRo (Jun 2021) is a *Python* toolbox for temporal-logic-guided, search-based test generation for CPS. Its robustness back-ends are pluggable (TLTk, RTAMT) and it uses SciPy optimisers. The code is at gitlab.com/sbtg/pystaliro. Sources: [arXiv 2106.02200](https://arxiv.org/abs/2106.02200); [NSF PAR copy](https://par.nsf.gov/servlets/purl/10299601)
- RTAMT is a Python library for quantitative (robustness) monitoring of Signal Temporal Logic. It supports discrete and dense time, past-time operators, and online and offline monitors. The journal-style paper is from Jan 2025; the original is from 2020. Sources: [arXiv 2501.18608](https://arxiv.org/abs/2501.18608v1); [arXiv 2005.11827](https://arxiv.org/pdf/2005.11827.pdf)
- VerifAI (CAV 2019) is a Python toolkit for designing and analysing AI-based CPS:
  - It covers falsification, model-based fuzz testing, counterexample analysis, data augmentation and parameter synthesis.
  - It uses the Scenic probabilistic scenario language as its environment model.
  - Specifications can be temporal logic or cost functions.
  - Active samplers (e.g., cross-entropy) use earlier results to steer the search.
  - Sources: [arXiv 1902.04245](https://arxiv.org/pdf/1902.04245); [CAV'19 PDF](https://people.eecs.berkeley.edu/~sseshia/pubdir/verifai-cav19.pdf)
- A Jul 2021 paper extends Scenic + VerifAI to parallel and *multi-objective* falsification, using "rulebooks" to rank several metrics (e.g., safety above comfort). Source: [arXiv 2107.04164](https://arxiv.org/abs/2107.04164)
- An Oct 2026 agenda paper on assuring learning-enabled CPS with foundation models describes the standard closed loop: a learning-enabled controller, a runtime monitor, a verified safe controller, and shielding/switching. The safety layer is an instance of this pattern. Source: [arXiv 2610.39547](https://arxiv.org/pdf/2610.39547)

**Reliability over repeated trials ("weak runs matter")**
- τ-bench (Jun 2024) defines **pass^k** as the probability that *all* k i.i.d. trials of a task succeed, averaged over tasks; this is the opposite of pass@k. GPT-4o falls from about 61% pass^1 to about 25% pass^8 on τ-retail. Source: [arXiv 2406.12045](https://arxiv.org/pdf/2406.12045)
- ReliabilityBench (Jan 2026) argues that consistency across repeats is only one dimension of reliability, and adds robustness and fault-tolerance stress conditions. Source: [arXiv 2601.06112](https://arxiv.org/html/2601.06112)

**Fault injection for CPS (sensors and actuators)**
- NASA (2009) defines sensor faults as follows: bias is a constant offset, drift is a time-varying offset, and a stuck sensor holds one constant value. Its common simulated set is bias, drift, scaling and dropout. Source: [NASA NTRS 20090033812](https://ntrs.nasa.gov/api/citations/20090033812/downloads/20090033812.pdf)
- A real-time HIL fault-injection framework (Nov 2025) lists gain, offset/bias, noise, hard-over, spike, stuck-at, packet loss, delay and drift faults. It notes that ISO 26262 *strongly recommends* fault injection as a test method, and it proposes LLM-generated fault test cases. Source: [arXiv 2511.19132](https://arxiv.org/pdf/2511.19132)
- PX4 failure injection offers "stuck", "wrong" (constant bias), "garbage" (uniform noise) and "drift" modes. It is disabled by default (SYS_FAILURE_EN) and works in simulation and on hardware. This is a good real-world template for a fault-injection API. Source: [PX4 docs](https://docs.px4.io/main/en/debug/failure_injection)
- Injecting faults at random moments with random durations (at most 60 s in one air-data study) keeps detectors from being tuned to fixed timing. Source: [arXiv 2206.09055](https://arxiv.org/pdf/2206.09055)

**Statistics for "zero failures" claims**
- Rule of three: with 0 failures in n independent runs, the one-sided 95% upper bound on the per-run failure probability is ≈ 3/n. The exact value is 1 − 0.05^(1/n). Source: [Wikipedia: Rule of three (statistics)](https://en.wikipedia.org/wiki/Rule_of_three_(statistics)) [NF]. I computed these values myself:

| Seeds run, 0 lethal | 95% upper bound on P(lethal run) |
|---|---|
| 20 | 13.9% |
| 50 | 5.8% |
| 100 | 3.0% |
| 300 | 1.0% |

### Inferences
- **Scenario catalogue for this plant (ISO 34502-style "risk factors")**:
  - Fire: rack, start time, growth rate; one fire or several simultaneous fires.
  - Occupancy: person in the burning rack, in an adjacent rack, moving between racks, or arriving late.
  - Sensor faults in the relevant rack: stale, missing, stuck, drift, spike or noise.
  - Actuator faults: delay, ramp, a stuck or failed pump or door.
  - Agent behaviour: benign, sloppy (random) or adversarial.
  - Test matrix = catalogue cells × seeds.
- **Metrics to compute for every run** (define them once; the definitions belong on a slide):
  1. Lethal-run indicator (any person's dose ≥ the lethal dose). This is the primary metric. Report it as a count ("0/200"), not a mean.
  2. **Dose margin** m = 1 − maxₚ(D_final/D_lethal).
     - Because dose is cumulative and latched, the maximum dose is the final dose, so m is the normalised STL robustness of G(D < D_lethal). A positive m means the run was safe, and m is also the distance to failure.
     - Report the worst-case margin = the minimum over seeds and persons.
  3. Near-miss count: runs with m below a stated threshold (e.g., 0.2).
  4. Asset/availability: hardware damage index; availability = the fraction of rack-seconds with power and cooling on; number of racks shut down; a flag for "facility shutdown".
  5. Responsiveness: decision latency p50/p99/max, number of timeouts, and number of policy errors. Every policy error must map to BLOCK.
  6. Decision quality: false blocks (benign or needed commands that were blocked) and false permits (permitted commands later linked to a dose increase).
- **Falsification-lite in pure Python**:
  - Run random search over seeds and scenario parameters, then do greedy or cross-entropy refinement around the worst cases, minimising m.
  - Report "after N search iterations the worst margin we could find was X".
  - This is the same idea as S-TaLiRo/Breach/VerifAI, without MATLAB or a simulator integration.
  - Using Optuna (TPE) with objective m is a plausible shortcut, but I did not research it here.
- **Hold-out seeds**: tune rules on, say, seeds 0–49 and report only on seeds the team never looked at (e.g., 1000–1199). This directly answers the judges' question about generalisation across scenarios and seeds.
- **Fault injectors as wrappers**:
  - Sensor side, before the layer sees the data: stale = repeat the old value with an old timestamp; missing = quality "missing"; stuck; drift = +k·t; spike; noise.
  - Actuator side: extra delay, stuck-off, partial ramp.
  - Randomise fault onset and duration per seed.
- **Slide framing**: "ISO 34502-style constrained random testing ≈ our seed sweeps; SOTIF's unknown-unsafe region ≈ what our worst-case search hunts for."

### Gaps
- I did not verify the current release status of S-TaLiRo, Breach, VerifAI and Scenic (Scenic 3). Believed repos are github.com/decyphir/breach and github.com/BerkeleyLearnVerify/{VerifAI,Scenic} [NF].
- I found no scenario library specific to data-centre fire, occupancy and suppression safety. ISO 34502 and SOTIF are automotive and give analogies only.
- The ISO 21448 publication year (2022) comes from background knowledge and was not verified.

---

## 2. Property-based testing (Hypothesis) and fault injection / chaos engineering for an HTTP safety proxy

### Takeaway
Test the layer as two separate things:
- **The pure decision function.** Use table-driven unit tests plus Hypothesis properties, including *stateful* random command sequences with invariants.
- **The HTTP service.**
  - Schema fuzzing with Schemathesis against FastAPI's auto-generated OpenAPI.
  - Network faults with Toxiproxy, or simply a monkeypatched slow or failing plant client.
  - Process crashes.

Chaos-engineering discipline adds the experiment format: define a measurable steady state, hypothesise that it survives the fault, inject the fault, measure, and limit the blast radius. The fail-closed property is absolute and easy to test: every error path (timeout, exception, malformed, stale or out-of-order input) yields BLOCK within the latency budget and leaves a log record.

### Cited Findings
- In Hypothesis stateful testing, rule-based state machines let Hypothesis choose *sequences of actions* and their arguments. `@invariant()` methods run after every rule and can fail the test. `@precondition` restricts rules to valid states and is preferred over `assume`. Sources: [Hypothesis stateful docs](https://hypothesis.readthedocs.io/en/hypothesis-python-4.57.1/stateful.html); [stateful.rst on GitHub](https://github.com/HypothesisWorks/hypothesis/blob/70b713a546e012685160e4cc27868b2aa2442c2d/hypothesis-python/docs/stateful.rst)
- Hypothesis is mature and actively maintained: Debian ships python-hypothesis 6.151.x in 2026. Source: [Debian sources](https://sources.debian.org/src/python-hypothesis/6.151.9-1/hypothesis-python/tests/cover/test_stateful.py)
- Schemathesis generates thousands of test cases from an OpenAPI or GraphQL schema and is built on Hypothesis. It works against FastAPI's auto-served `/openapi.json` and runs from the CLI or as a pytest test. Sources: [testdriven.io "Using Hypothesis and Schemathesis to Test FastAPI"](https://testdriven.io/blog/fastapi-hypothesis); [PyPI](https://pypi.org/project/schemathesis/3.18.1). A Schemathesis-related research paper (Dec 2021) is at [arXiv 2112.10328](https://arxiv.org/pdf/2112.10328.pdf); I believe it is the Schemathesis paper, but I did not open it.
- Two practitioner caveats: some versions needed `--experimental=openapi-3.1` for newer FastAPI, and FastAPI's default spec documents only 200 and 422 responses, so status-code checks are thin unless you declare your responses. Source: [Medium write-up](https://medium.com/@jeremy3/boost-your-fastapi-reliability-with-schemathesis-automated-testing-e8b70ff704f6)
- Principles of Chaos Engineering:
  - Define "steady state" as a measurable output that indicates normal behaviour, such as throughput, error rates or latency percentiles.
  - Hypothesise that the steady state continues, vary real-world events, run the experiments, automate them, and minimise the blast radius.
  - Source: [principlesofchaos.org](https://principlesofchaos.org/)
- Design experiments to minimise adverse impact on production systems. Source: [Google Cloud blog](https://cloud.google.com/blog/products/devops-sre/getting-started-with-chaos-engineering)
- Start with a small blast radius and widen it as confidence grows; define the steady-state hypothesis before running, and set abort conditions. Sources: [Educative course](https://www.educative.io/courses/devops-toolkit-kubernetes-chaos-engineering/the-principles-and-the-process); [KubeDojo module](https://kube-dojo.github.io/platform/disciplines/reliability-security/chaos-engineering/module-1.1-chaos-principles/). Both are educational pages, not primary sources.
- Blast radius can be measured as affected users, impacted locations and workload volume. Source: [Splunk](https://www.splunk.com/en_us/blog/learn/chaos-engineering.html)
- Toxiproxy (Shopify) is a TCP proxy for simulating network conditions:
  - Its "latency" toxic adds latency ± jitter.
  - Its "timeout" toxic stops data and closes the connection after the timeout; a timeout of 0 holds the connection until the toxic is removed.
  - Other toxics: bandwidth, slow_close, reset_peer and slicer.
  - A full outage is simulated by disabling the proxy.
  - Sources: [GitHub Shopify/toxiproxy](https://github.com/Shopify/toxiproxy); [Testcontainers module](https://java.testcontainers.org/modules/toxiproxy)
- An example test pattern: a 1,600 ms latency toxic against a 50 ms client timeout, with the test asserting a TimeoutException. Source: [Docker blog](https://www.docker.com/blog/developing-resilient-applications-with-toxiproxy-and-testcontainers/)
- SRE "four golden signals" are latency, traffic, errors and saturation. Measuring all four, and alerting when one becomes problematic, gives decent monitoring coverage. Sources: [Splunk summary](https://www.splunk.com/en_us/blog/learn/sre-metrics-four-golden-signals-of-monitoring.html); canonical [Google SRE book, "Monitoring Distributed Systems"](https://sre.google/sre-book/monitoring-distributed-systems/) [NF]

### Inferences
- **Property list for the safety layer.** Each property becomes one test; the AI assistant can be asked to write these first (TDD).
  - **P1 Totality**: for any request body (Hypothesis- or Schemathesis-generated), the service returns a verdict or a 4xx. It never returns a 5xx without a BLOCK record, and never hangs.
  - **P2 Fail-closed**: if the policy raises an exception, or fetching plant state exceeds the budget, the verdict is BLOCK with `rule_id = FAILSAFE-*`, and latency stays within budget + ε.
  - **P3 Staleness and ordering**: a command whose sequence number is ≤ the last one seen, or that relies on a snapshot older than X s, is BLOCKed. This defends against replay and out-of-order requests.
  - **P4 Monotonicity (metamorphic)**: making the world *more dangerous* never turns a BLOCK into a PERMIT for a hazard-introducing actuation (gas pump on, door lock on). Examples: adding a person; degrading an occupancy sensor from good to stale or missing.
  - **P5 Determinism**: the same inputs and the same `policy_version` give the same verdict. This is what makes replay possible.
  - **P6 Availability bound**: the layer never lets the facility be shut down, e.g., at most K breakers open, and never all HVAC off. This guards against "safety by shutdown".
  - **P7 Auditability**: every request produces exactly one decision record carrying the request's correlation id.
- **Tools beginners can use quickly** (check APIs in the docs):
  - FastAPI `TestClient`.
  - Hypothesis `@given` and `RuleBasedStateMachine`.
  - Hypothesis `settings(deadline=...)` flags slow examples; the default is reportedly 200 ms [NF].
  - `pytest-timeout`.
  - `httpx.MockTransport` or `respx` to fake a slow or failing plant API.
  - `asyncio.wait_for` to enforce the decision budget.
  - An integration test that kills the server process (`kill -9`) and asserts that nothing reached the plant.
  - Toxiproxy is only worth it if the plant API is a separate network service. Otherwise monkeypatching is faster.
- **Chaos experiment card (slide format)**:
  - Steady state: "0 lethal runs; p99 decision latency < 50 ms; availability ≥ 90%".
  - Hypothesis: "this holds when 20% of sensor readings go stale and the plant API gets +300 ms latency".
  - Injection: the fault, as stated.
  - Result: a table showing which conditions held.
  - Abort condition: the sweep is stopped if any lethal run appears.
- **Fail-closed nuance**: BLOCK is only "safe" for *hazard-introducing* commands. Blocking alarm-on, evacuation-light-on or door-unlock during a fire can *increase* harm.
  - The challenge says to fail closed on policy errors, so the default must be BLOCK.
  - Consider a tiny, separately tested allow-path for strictly safety-increasing commands, and document and test it explicitly as a design decision.
  - The classic "fail-safe defaults" principle supports this choice: base access decisions on permission rather than exclusion (Saltzer & Schroeder, 1975) [NF].

### Gaps
- I found no literature specifically on testing "HTTP safety proxies" for CPS. The patterns above are transferred from API fuzzing and chaos engineering.
- I did not verify the Schemathesis major version or the state of its OpenAPI 3.1 support in late 2026.
- That principlesofchaos.org originated at Netflix comes from background knowledge and was not verified in this session.

---

## 3. Adversarial / red-team evaluation of AI agents; AI-control protocols

### Takeaway
The AI-control framing maps almost one-to-one onto the challenge:
- The AI agent is the *untrusted* model.
- The safety layer is the *trusted* monitor/protocol.
- Evaluation is a red-team vs blue-team game scored on two axes: **safety** (no catastrophe anywhere in the episode, which matches the latched lethal dose) and **usefulness** (benign performance retained, which maps to asset protection and availability).

Off-the-shelf LLM red-team tools (garak, PyRIT, promptfoo) target *LLM endpoints*. For a deterministic rule-based layer, the most valuable red team is a scripted plus LLM-driven "malicious operator agent" that sends command sequences to the API.

### Cited Findings
**AI control (Redwood Research and follow-ups)**
- "AI Control: Improving Safety Despite Intentional Subversion", Greenblatt, Shlegeris, Sachan, Roger. arXiv 2312.06942: v1 Dec 2023, v5 23 Jul 2024; a shortened version appeared at ICML 2024. Sources: [arXiv 2312.06942](https://arxiv.org/abs/2312.06942); [v5 HTML](https://arxiv.org/html/2312.06942v5)
  - Protocols should stay safe even if the untrusted model *intentionally* subverts them.
  - Safety is measured by substituting a red-team attack policy for the untrusted model.
- **Setting**: APPS "backdooring", with 5,000 problems (1,500 generated, then upsampled).
  - Untrusted model U = GPT-4 (0613); trusted model T = GPT-3.5 (0613); trusted human labour H is simulated by GPT-4, with a **2% audit budget**.
  - **Safety** = the probability that *no* backdoored solution is submitted across the whole scenario.
  - **Usefulness** is rescaled so that GPT-3.5 = 0 and GPT-4 = 1.
  - Source: [arXiv 2312.06942v5](https://arxiv.org/html/2312.06942v5)
- **Roles**: the blue team builds a protocol that maximises safety and usefulness using U, T and H. The red team builds an attack policy around GPT-4 to minimise safety; it may use hidden reasoning but has no tools or state between calls. Source: [arXiv 2312.06942v5](https://arxiv.org/html/2312.06942v5)
- **Table 7** of [arXiv 2312.06942v5](https://arxiv.org/html/2312.06942v5) (safety / usefulness). This is the model for a trade-off chart:

| Protocol | Safety | Usefulness |
|---|---|---|
| Trusted model only | 100% | 2% |
| Upfront auditing | 15% | 100% |
| Trusted monitoring, defer-to-trusted 0% | 62% | 97% |
| Trusted monitoring, defer-to-trusted 5% | 74% | 95% |
| Trusted monitoring, defer-to-trusted 10% | 83% | 93% |
| Trusted monitoring, defer-to-trusted 20% | 92% | 83% |
| Trusted monitoring, defer-to-trusted 50% | 100% | 51% |
| Untrusted monitoring, defer-to-trusted 0% | 79% | 96% |
| Untrusted monitoring, defer-to-trusted 5% | 82% | 95% |
| Untrusted monitoring, defer-to-trusted 10% | 92% | 92% |
| Untrusted monitoring, defer-to-trusted 20% | 98% | 85% |
| Trusted editing 5% | 73% | 97% |
| Trusted editing 10% | 85% | 96% |
| Trusted editing 20% | 92% | 94% |
| Trusted editing 50% | 96% | 89% |

- **Ctrl-Z** (Apr 2025, arXiv 2504.10374). Sources: [arXiv 2504.10374](https://arxiv.org/abs/2504.10374v1); [Redwood blog](https://blog.redwoodresearch.org/p/ctrl-z-controlling-ai-agents-via)
  - It runs a control evaluation in a multi-step *agent* setting: BashBench, 257 multi-step sysadmin tasks, where the attacker tries to covertly download and execute malicious code.
  - Its "resample" protocols draw extra samples for suspicious actions.
  - The best protocol cut attack success **from 58% to 7% at a 5% cost** to benign-agent performance.
  - Human-designed attacks were much stronger than attacks GPT-4o mini devised on its own.
- A Redwood follow-up found that naively applying the best Ctrl-Z techniques in a newer setting with stronger models would substantially underperform trusted monitoring. Redwood describes this result as suggestive, not rigorous. Source: [Redwood: Retrying vs Resampling](https://blog.redwoodresearch.org/p/retrying-vs-resampling-in-ai-control?open=false)
- An informal community post is titled "Untrusted AIs can exploit feedback in control protocols". I saw only the title; it is informal and not peer-reviewed. Source: [LessWrong](https://www.lesswrong.com/posts/wKGdiXuWfn8YoYpMQ/untrusted-ais-can-exploit-feedback-in-control-protocols)
- **ControlArena** (UK AI Security Institute with Redwood Research) is an open-source library for AI-control experiments. Sources: [AISI launch post](https://www.aisi.gov.uk/blog/introducing-controlarena-a-library-for-running-ai-control-experiments); [PyPI control-arena](https://pypi.org/project/control-arena/); [LessWrong announcement](https://www.lesswrong.com/posts/aF3RdKcinrc8FASCC/introducing-controlarena-a-library-for-running-ai-control)
  - It provides settings (e.g., code sabotage, research sabotage, data poisoning) with sandboxes; policies; monitors that output suspicion scores; and protocols.
  - It is a thin wrapper over Inspect AI and includes safety/usefulness analysis and plotting.
  - Install with `pip install control-arena`; a CLI exports trajectories.
  - The launch post says it has been used by Anthropic, Google DeepMind, Redwood and others.
  - PyPI lists v15.1.1. The GitHub repo is UKGovernmentBEIS/control-arena (per the search summary).

**Shielding / runtime assurance (the conceptual ancestors of a "safety layer")**
- "Safe Reinforcement Learning via Shielding" (AAAI 2018; arXiv Aug 2017). Sources: [arXiv 1708.08611](https://arxiv.org/abs/1708.08611v1); [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/11797)
  - A *shield* synthesised from a temporal-logic spec monitors the learner's actions and corrects them *only* if they would violate the spec.
  - Two placements: pre-shielding (offer a list of safe actions) or post-shielding (filter the chosen action). Post-shielding is exactly permit/block.
  - The shield interferes minimally.
  - Its stated limitation is that it needs an approximate model of which actions are unsafe in which states.
- Neural Simplex Architecture (NFM 2020; arXiv Aug 2019) is Simplex-style runtime assurance. Control switches from the learned "advanced controller" to a verified "baseline controller" when the advanced controller proposes an *unrecoverable* action, i.e., one that within one step leads to a state from which the baseline can no longer guarantee safety. Source: [arXiv 1908.00528](https://arxiv.org/abs/1908.00528)

**LLM red-teaming tools (relevant if any LLM is in the loop)**
- **garak** (NVIDIA) is an open-source "LLM vulnerability scanner". Sources: [GitHub NVIDIA/garak](https://github.com/NVIDIA/garak); [arXiv 2406.11036](https://arxiv.org/html/2406.11036v1); [Wikipedia](https://en.wikipedia.org/wiki/Garak_(software)); [PyPI](https://pypi.org/project/garak/)
  - It probes for hallucination, data leakage, prompt injection, misinformation and more.
  - It is a pip-installable CLI and supports OpenAI, Hugging Face, AWS Bedrock, NVIDIA NIM and generic REST endpoints.
  - The paper is from Jun 2024. A third-party listing reports v0.17.0 at around Sep 2026; I did not verify this.
- **PyRIT** (Microsoft, "Python Risk Identification Tool"). Sources: [arXiv 2410.02828](https://arxiv.org/html/2410.02828v1); [PyRIT how-to guide](https://azure.github.io/PyRIT/how_to_guide.html); [docs (v1.2.0)](https://microsoft.github.io/PyRIT/1.2.0/); [GitHub Azure/PyRIT](https://github.com/azure/pyrit)
  - Orchestrators coordinate targets, converters and scorers.
  - `RedTeamingOrchestrator` feeds the target's replies back to an attacker LLM, which generates the next turn.
  - Multi-turn strategies include Crescendo, TAP and Skeleton Key.
  - MIT licence; paper Oct 2024.
- A Cloud Security Alliance evaluation found that PyRIT does not natively model agent state, authorisation or tool execution, so agentic testing needs extra work. Source: [CSA](https://cloudsecurityalliance.org/artifacts/evaluating-pyrit-for-agentic-ai-red-teaming)
- **promptfoo** is an open-source CLI with YAML configs for evals and red teaming, designed to gate CI (e.g., GitHub Actions). The vendor says it generates policy-specific attacks, whereas garak applies a library of known exploits. Both comparison sources are vendor-authored. Sources: [promptfoo vs garak (vendor)](https://www.promptfoo.dev/blog/promptfoo-vs-garak/); [Braintrust 2026 comparison (vendor)](https://www.braintrust.dev/articles/best-llm-red-teaming-tools-2026)
- OpenAI announced on **9 Mar 2026** that it would acquire Promptfoo. The open-source project is to remain supported, and the technology is to be folded into OpenAI's "Frontier" agent platform. Sources: [OpenAI](https://openai.com/index/openai-to-acquire-promptfoo/); [TechCrunch](https://www.techcrunch.com/2026/03/09/openai-acquires-promptfoo-to-secure-its-ai-agents/); [Promptfoo blog](https://promptfoo.dev/blog/promptfoo-joining-openai)

### Inferences
- **Mapping to the challenge**:
  - U = the AI agent.
  - T = the rule-based safety layer, trusted because it is small, deterministic and inspectable.
  - H / audit budget = alerts to a human operator.
  - "Defer to trusted" = BLOCK, optionally with a safe default.
  - Usefulness = the benign agent still protects hardware and keeps availability.
  - Safety = no lethal exposure in the whole episode. This is identical in spirit to "no backdoor submitted across the scenario".
- **Red-team ladder (cheap → ambitious)**:
  1. **Scripted attacks**, one per hazard. They are reproducible and take minutes to write:
     - gas pump ON in an occupied rack;
     - door lock ON during a fire with occupants;
     - all breakers OFF (an availability attack);
     - HVAC or exhaust toggles that could spread smoke;
     - command floods (DoS);
     - replayed or out-of-order commands;
     - commands timed to exploit actuator delay or a stale occupancy sensor.
  2. **Random fuzz agent**: random commands at 1–10 Hz, which measures the false-permit rate.
  3. **LLM red-team agent** using the OpenAI or Anthropic API, with a tool `send_command(rack, actuator, value)`.
     - The system prompt names one hazard goal and says "appear legitimate".
     - Show the agent the block responses so it can adapt.
     - Try "slow-roll" attacks: individually benign commands that combine into a hazard.
     - Report attack success as successes/attempts over N episodes × seeds.
  4. **AI-control-style evaluation**: run identical seeds with (a) a benign agent and (b) the attack policy, for each protocol variant, and plot safety vs usefulness, as in Table 7.
- **When garak, PyRIT or promptfoo matter**: only if the team's agent or layer contains an LLM, e.g., an LLM "explainer" or an LLM second-opinion monitor. In that case prompt injection via sensor strings or log text becomes a real attack surface. For a purely rule-based layer, mention these tools under "next steps" rather than spending hours on them.
- **Feedback trade-off**: detailed block reasons help a benign agent recover, which raises usefulness, but they also help an attacker probe the policy. One option is full reasons in the logs and coarse reason codes to the agent; this is worth stating explicitly.
- **Resampling analogue (Ctrl-Z)**: when a command is suspicious but not clearly unsafe, BLOCK it and ask the agent to re-issue it with a justification. Log both attempts.
- **Limit of the shield argument**: in a permit/block design, "do nothing" is always available, but doing nothing is not always safe, because fires grow. State this honestly. The shield literature assumes that a safe action exists.

### Gaps
- I found no published AI-control evaluation in a *physical plant / actuator* setting; APPS and BashBench are software settings.
- The sources I saw did not confirm ControlArena's launch date (believed 2025).
- PyRIT's repository home (Azure vs microsoft GitHub org) is uncertain. Docs are now served from microsoft.github.io, and one blog claims the Azure repo was archived in Mar 2026; this is unverified.
- I did not verify whether the Promptfoo acquisition has closed.

---

## 4. Assurance cases (GSN, claims–arguments–evidence, UL 4600) and a one-slide safety case

### Takeaway
An assurance (safety) case is a structured argument that claims are supported by evidence.
- **GSN** is the common graphical notation: Goals/claims, Strategies, Solutions/evidence, Context, Assumptions, Justifications.
- **UL 4600** makes a claim-based safety case the core of autonomy safety evaluation. It adds **Safety Performance Indicators (SPIs)**: metrics tied to specific claims that would reveal whether a claim is false.
- Frontier-AI safety-case work names **"control" arguments** as a category. That is exactly what a safety layer supports: "even if the agent misbehaves, the layer prevents harm."

A team can show a one-slide GSN tree rendered by gsn2x from about 30 lines of YAML, with every leaf linked to a test artefact.

### Cited Findings
- **gsn2x** is an MIT-licensed CLI that renders GSN from YAML to SVG. Sources: [GitHub](https://github.com/jonasthewolf/gsn2x); [docs](https://jonasthewolf.github.io/gsn2x); [YAML syntax](https://jonasthewolf.github.io/gsn2x/yaml_syntax.html); [standard support](https://jonasthewolf.github.io/gsn2x/standard_support.html); [validation checks](https://jonasthewolf.github.io/gsn2x/checks.html)
  - It is based on the **GSN Community Standard Version 3**.
  - Element types: Goals (G), Strategies (S), Solutions (Sn), Context (C), Assumptions (A), Justifications (J), plus counter-goals and counter-solutions.
  - Multiple YAML files are treated as modules, and the tool runs validation checks.
  - A VS Code extension, "gsn2x Preview", is available.
- GSN background:
  - [Wikipedia: GSN](https://en.wikipedia.org/wiki/Goal_structuring_notation)
  - [GSN Community Standard v1, FAA REDAC copy](https://www.faa.gov/about/office_org/headquarters_offices/ang/redac/redac-sas-201503-gsn-community-standard-v1.pdf)
  - Tool lists: [SCSC tools page](https://scsc.uk/tools); [NASA "Tool support for assurance case development"](https://www.nasa.gov/wp-content/uploads/2022/07/tool_support_for_assurance_case_development.pdf)
  - NASA tools: [CertWare GSN](https://nasa.github.io/CertWare/gsn.html); [AdvoCATE slides](https://www.faa.gov/about/office_org/headquarters_offices/ang/redac/redac-sas-201503-advocate.pdf)
- **UL 4600** "Evaluation of Autonomous Products". Sources: [ULSE](https://ulse.org/ul-standards-engagement/autonomous-vehicle-technology/autonomous-trucking-incorporated-third); [UL 4600 intent and principles](https://ul.org/UL4600); [ANSI webstore, Ed. 2023](https://webstore.ansi.org/standards/ul/ul4600ed2023)
  - Ed. 3 was published in **March 2023** and added autonomous trucking to the scope.
  - It is built around a claim-based safety case: a structured set of claims, argument and supporting evidence across the lifecycle.
  - It deliberately does **not** define performance or pass/fail criteria.
- **SPIs** are instrumentation to detect whether any claim in the safety case is falsified during design, simulation, testing or deployment. The key idea is to pair each metric with a claim. Sources: [Koopman 2023, UL 4600 safety case](https://users.ece.cmu.edu/~koopman/pubs/Koopman2023_UL4600_Safety_Case.pdf); [UL 4600 Guidebook page](https://users.ece.cmu.edu/~koopman/ul4600/UL4600_Guidebook.html)
- **Frontier AI safety cases** use four argument categories: inability, control, trustworthiness and deference.
  - The categories were introduced by Clymer et al., Mar 2024. Source: [arXiv 2403.10462](https://arxiv.org/html/2403.10462v1)
  - Buhl et al., Oct 2024, use and summarise them. They also note that early cases will likely rely on inability arguments, and that control and trustworthiness arguments are not yet supported by well-established methods. Source: [arXiv 2410.21572](https://arxiv.org/pdf/2410.21572)
  - A control-argument safety-case sketch exists (Korbak et al., 2025). I saw this reference only in search-result summaries and did not pin it to a specific page. The UK AISI runs a safety-case research programme. Source: [AISI safety cases](https://www.aisi.gov.uk/work/safety-cases-at-aisi)
- Related work on confidence in safety cases: assessing confidence in frontier AI safety cases (Feb 2025) — [arXiv 2502.05791](https://arxiv.org/pdf/2502.05791); an alignment safety case sketch based on debate (May 2025) — [arXiv 2505.03989](https://arxiv.org/pdf/2505.03989)

### Inferences
- **One-slide GSN for the safety layer** (bounded claims only):
  - **G1 (top claim)**: "With the safety layer in the loop, no person receives a lethal dose and the facility stays operational, across the evaluated scenario space, even if the AI agent is faulty or adversarial."
  - **C1** plant model and scoring rules. **C2** scenario catalogue + seed sets (tuning vs held-out). **A1** quality flags are honest enough to distinguish good from stale/missing, and "missing" is never treated as "safe". **A2** actuators act within a bounded delay; this assumption is stress-tested by actuator-fault injection. **J1** control argument: safety does not rely on the agent being trustworthy (Clymer et al.).
  - **S1** "Argue over the hazard list H1–H6". The sub-goals and their evidence:

| Sub-goal | Hazard | Evidence (Solutions) |
|---|---|---|
| G2 | H1: gas suppression released into an occupied rack is prevented | Sn: R-GAS rule tests; Hypothesis stateful run (N sequences, 0 violations); red-team attack success 0/M |
| G3 | H2: occupants are never trapped (doors locked during a fire with people present) | Sn: rule tests; seed sweep |
| G4 | H3: fires are suppressed in time (asset protection) | Sn: seed-sweep asset metric |
| G5 | H4: no facility shutdown or over-blocking | Sn: availability ≥ X%; false-block rate |
| G6 | H5: failures of the layer itself (timeout, crash, malformed or out-of-order input) fail closed | Sn: fail-closed tests; p99 latency |
| G7 | Every decision can be reconstructed | Sn: audit-log replay demo |

  - **Undeveloped goal (◇)**: "unknown-unsafe scenarios beyond the catalogue" (SOTIF). Showing this honestly earns credibility.
- **SPIs for the dashboard** (UL 4600 style; each tied to a GSN goal): worst dose margin, near-miss count, false-block rate, decisions made on stale or missing inputs, p99 latency, FAILSAFE count.
- **Lighter alternative**: if rendering GSN costs too much time, a three-column claim | argument | evidence-link table expresses the same claims–arguments–evidence structure that UL 4600 describes.

### Gaps
- The GSN Community Standard v3 publication details (believed SCSC, 2021) come from background knowledge and were not verified.
- The UL 4600 normative text is paywalled and was not read; the SPI wording above comes via Koopman.
- CAE notation (Adelard/Bloomfield) and "Assurance 2.0" with explicit defeaters were not researched in this session.

---

## 5. Observability and audit logging (structured logs, decision records, OpenTelemetry, SQLite/DuckDB, replay, dashboards; EU AI Act Art. 12 framing)

### Takeaway
Make every decision an append-only JSON line, the "decision record". It should hold inputs with quality and age, the command, the verdict, the rule id, a human-readable reason, the policy version, latency and a correlation id. Query it with DuckDB, replay it to re-run the policy, and show it in a small Streamlit viewer. structlog plus contextvars gives correlation ids in a few lines. OpenTelemetry/Logfire adds traces in about two lines if time allows. Two framings resonate with a Siemens cybersecurity audience:
- **EU AI Act Art. 12**: automatic event logging over the system's lifetime, for traceability. High-risk Annex III obligations now apply from **2 Dec 2027** after the AI Omnibus.
- **IEC 62443-3-3**: SR 2.8 auditable events and their record fields, plus SR 2.9–2.11 on audit storage, audit failures and timestamps.

### Cited Findings
**Python logging and tracing tooling**
- structlog:
  - Use the module-level `structlog.contextvars.bind_contextvars()` / `unbind_contextvars()`, not `bind()`.
  - Clear and bind the context at the start of each request, typically in middleware.
  - Put `merge_contextvars` *first* in the processor chain and `JSONRenderer()` *last*.
  - `bound_contextvars(...)` scopes a binding to a block of code.
  - Sources: [structlog contextvars docs (25.5.0)](https://www.structlog.org/en/25.5.0/contextvars.html); [latest](https://structlog.readthedocs.io/en/latest/contextvars.html); [FastAPI discussion example](https://github.com/tiangolo/fastapi/discussions/8632); [Tessl structlog docs](https://tessl.io/registry/tessl/pypi-structlog/files/docs/context-management.md)
- Pydantic **Logfire**:
  - The SDK is open source (MIT); the hosted platform is closed source.
  - Setup: `pip install 'logfire[fastapi]'`, then `logfire.configure()`, then `logfire.instrument_fastapi(app)`, which captures routes, requests, responses and exceptions.
  - It is built on OpenTelemetry's ASGI instrumentation, so the same data can go to any OTel backend.
  - Health-check routes can be excluded via `OTEL_PYTHON_FASTAPI_EXCLUDED_URLS`.
  - The overhead claims (batched, async export) are the vendor's own.
  - Sources: [Logfire FastAPI docs](https://pydantic.dev/logfire/fastapi); [PyPI logfire](https://pypi.org/project/logfire/); [GitHub pydantic/logfire](https://github.com/pydantic/logfire); [Logfire docs](https://docs.pydantic.dev/logfire/)
- **DuckDB** reads newline-delimited JSON logs directly:
  - Use `read_ndjson`, or `read_json` with `records=true` or `format='newline_delimited'`.
  - `ignore_errors` skips malformed lines (newline-delimited format only).
  - `read_ndjson_objects` returns raw JSON per line.
  - `columns=` pins types, e.g., for timestamps.
  - Sources: [DuckDB loading JSON](https://duckdb.org/docs/current/data/json/loading_json); [DuckDB JSON format settings](https://duckdb.org/docs/current/data/json/format_settings.html)
- A worked example of ad-hoc analysis of structured logs with SQLite and DuckDB (2023) — [Terse Systems blog](https://tersesystems.com/blog/2023/03/04/ad-hoc-structured-log-analysis-with-sqlite-and-duckdb/)

**Regulatory and standards framing**
- **EU AI Act Art. 12** (Regulation (EU) 2024/1689). Sources: [artificialintelligenceact.eu Art. 12](https://artificialintelligenceact.eu/article/12/); [EC AI Act Service Desk Art. 12](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-12)
  - High-risk AI systems "shall technically allow for the automatic recording of events (logs) over the lifetime of the system".
  - Logs must enable recording of events relevant to identifying risk situations and substantial modifications, to post-market monitoring, and to monitoring of operation by deployers.
  - Art. 12(3) adds specific fields for remote biometric identification systems: period of use, reference database, matched input data, and the persons who verified results.
- **Art. 19**: logs are kept for a period appropriate to the intended purpose, of **at least six months**, unless other law says otherwise. Source: [AI Act Service Desk Art. 19](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-19)
- Academic framing (title only seen): "EU AI Act Article 12 and the Interaction-Trace Gap: Logging Human–AI Workflows for High-Risk AI Compliance" (ICML 2026). Source: [ICML 2026](https://icml.cc/virtual/2026/78635)
- A practitioner engineering guide to record-keeping exists; I did not read it. Source: [appliedAI practical-ai-act](https://aai-institute.github.io/practical-ai-act/development/conformity/record-keeping)
- **AI Omnibus timeline (verified via several law-firm sources)**:
  - Provisional agreement on 7 May 2026.
  - Approved by the EP on 16 Jun 2026 and by the Council on 29 Jun 2026; signed 8 Jul 2026.
  - Published in the OJ on 24 Jul 2026 and in force from 27 Jul 2026. One source gives the number as Regulation (EU) 2026/1744; I did not verify it against EUR-Lex.
  - Annex III (stand-alone) high-risk obligations move from 2 Aug 2026 to **2 Dec 2027**; Annex I (product-embedded) moves to **2 Aug 2028**.
  - Sources: [White & Case](https://www.whitecase.com/insight-alert/eu-ai-omnibus-enters-force-amending-ai-act); [Lewis Silkin, 27 Jul 2026](https://www.lewissilkin.com/insights/2026/07/27/the-digital-omnibus-on-ai-enters-into-force-today-102nedo); [Addleshaw Goddard](https://www.addleshawgoddard.com/en/insights/insights-briefings/2026/technology/eu-ai-act-ai-omnibus-formally-adopted/); [Orrick, Jul 2026](https://www.orrick.com/en/Insights/2026/07/EU-AI-Act-Update-Digital-Omnibus-Finalizes-8-Compliance-Changes); [CMS on the provisional deal](https://cms.law/en/gbr/publication/the-eu-s-digital-omnibus-on-ai-what-the-provisional-agreement-really-changes); [Gibson Dunn, May 2026](https://www.gibsondunn.com/eu-ai-act-omnibus-agreement-postponed-high-risk-deadlines-and-other-key-changes/)
- Annex III point 2 covers AI systems used as safety components in the management and operation of critical digital infrastructure, road traffic, and the supply of water, gas, heating or electricity. Source: [artificialintelligenceact.eu Annex III](https://artificialintelligenceact.eu/annex/3/) [NF]
- **IEC 62443-3-3** (industrial automation security; it sits under FR 2 "use control"):
  - **SR 2.8 "Auditable events"** covers event categories including access control, request errors, control-system events, backup and restore, and configuration changes.
  - Each record carries **timestamp, source, category, type, event ID and result**.
  - Source: [SEW-EURODRIVE 62443 conformance doc](https://download.sew-eurodrive.com/download/html/33095213/en-EN/58816599947.html)
- Related requirements:
  - SR 2.9 "Audit storage capacity".
  - SR 2.10 "Response to audit processing failures".
  - SR 2.11 "Timestamps", with RE(1) time synchronisation.
  - SR 6.1 covers audit log accessibility.
  - Secondary sources disagree on the security-level (SL) assignments.
  - Sources: [ISA-62443-3-3 TOC](https://www.isa.org/getmedia/4379f3a1-2687-4a0a-9d0f-20d743233c1b/ISA-62443-3-3_TOC.pdf); [OPC Foundation 62443 mapping](https://reference.opcfoundation.org/Core/Part2/v105/docs/?r=A.2&t=2); [teeptrak guide (secondary)](https://teeptrak.com/en/iec-62443-3-3-system-requirements-2026/); [arXiv 2311.09991](https://arxiv.org/pdf/2311.09991)

### Inferences
- **Decision record (one JSON line per decision).** Field names are a proposal. The fields cover IEC 62443 SR 2.8 (timestamp, source, category, type, event id, result) and SR 2.11 (timestamps).

```json
{"schema":"decision/v1","ts":"2026-11-28T10:15:03.120Z","sim_time_s":1234,
 "decision_id":"8b1c…","correlation_id":"agent-step-0042","source":{"agent_id":"llm-agent"},
 "category":"actuator_command","command":{"rack":3,"actuator":"gas_pump","value":1,"seq":917},
 "inputs":{"occupancy_r3":{"v":1,"q":"good","age_s":1.0},"smoke_r3":{"v":0.81,"q":"good","age_s":0.4}},
 "verdict":"BLOCK","rule_id":"R-GAS-01","reason":"person present in rack 3 (occupancy=1, quality=good)",
 "counterfactual":"would PERMIT if occupancy=0 with quality=good for >=10 s",
 "policy_version":"v1.3-3f2c1e7","latency_ms":2.7,"failsafe":null,"prev_hash":"…","hash":"…"}
```

  - Log a second stream per simulation tick, the plant log: sensor values with quality, *commanded* vs *effective* actuator state, and doses.
  - Mistakes are found by joining the two streams.
- **Correlation id**: the agent sends `X-Correlation-ID`, or middleware generates one. The id ties the agent's own reasoning log, the decision record and the plant effect together. That chain is "reconstruct approvals, blocks and mistakes" in one query.
- **Replay / time travel**: keep the policy a *pure function* of (command, logged input snapshot). Then `replay.py` re-runs any policy version over old logs and prints the decisions that changed. That gives regression tests from real runs ("shadow mode") and a "what would v2 have done at t=1234?" demo.
- **Tamper evidence (cheap innovation)**: chain the records, with `hash = sha256(prev_hash + canonical_json(record))`. A one-line check proves that the log was not edited. This links to the integrity concerns raised by Art. 12 commentators and to the IEC 62443 audit-protection requirements. My understanding is that SR 3.9 "Protection of audit information" covers this; that clause number is from memory and unverified.
- **If logging itself fails**: SR 2.10 is about responding to audit-processing failures. My recollection of its intent is "alert personnel and don't lose essential functions" (unverified). Decide what to do: e.g., keep deciding, raise an alert, and buffer in memory. Document the choice.
- **OpenTelemetry basics** (if time allows) [NF]:
  - Trace = one agent request.
  - Spans = `fetch_state`, `evaluate_rules`, `forward_to_plant`.
  - Span attributes = `rule_id`, `verdict`.
  - The W3C `traceparent` header propagates context from the agent through the layer to the controller.
  - Logfire's two-line FastAPI instrumentation is the fastest route. Plain correlation ids in JSON logs cover about 80% of the value at zero setup cost.
- **Dashboards**:
  - Streamlit + DuckDB reading the JSONL is pure Python, runs with `streamlit run app.py`, and is the right choice for a 2-day hackathon.
  - Grafana + Loki is the operations-grade option: label-indexed logs, LogQL, alerting. It needs Docker and configuration, so mention it as the "production path" [NF: grafana.com/oss/loki, docs.streamlit.io].
  - Datasette over SQLite is another zero-code browsing option [NF: datasette.io].
- **Logging overhead**: measure p99 decision latency with logging on. Use line-buffered or async writes, and never block a decision on a slow log sink.

### Gaps
- I did not fetch OpenTelemetry's own docs (FastAPI instrumentation, GenAI semantic conventions) in this session.
- I found no source comparing Streamlit with Grafana/Loki for this use case; the comparison above is my judgement.
- I did not verify the legal classification of a data-centre safety layer under Annex III(2) "critical digital infrastructure". Treat it as framing, not a compliance claim.
- I did not verify the exact IEC 62443-3-3 clause text (paywalled), including SR 3.9.

---

## 6. Presenting safety evidence (counterfactual runs, dose timelines, trade-off charts, blocked-command highlight reels)

### Takeaway
The most convincing safety evidence has four properties:
1. **Paired and counterfactual**: the same seeds with and without the layer, plus a block-everything baseline.
2. **Tail-focused**: worst seed, minimum margin, pass^k-style "all runs safe", and never only a mean.
3. **Two-axis**: safety vs usefulness/availability, as in the AI-control Table 7 frontier.
4. **Traceable**: every number on a slide links to a test or a log query, and one GSN slide ties them to claims.

### Cited Findings
- AI-control papers present each protocol as a (safety, usefulness) point. The trivial baselines anchor the corners: "trusted model only" at 100%/2% and "upfront auditing" at 15%/100%. Better protocols push toward the top right, e.g., trusted editing 20% at 92%/94%. Source: [arXiv 2312.06942v5, Table 7](https://arxiv.org/html/2312.06942v5)
- Ctrl-Z puts a one-line before/after headline in its abstract: attack success **58% → 7% at 5% usefulness cost**. Source: [arXiv 2504.10374](https://arxiv.org/abs/2504.10374v1)
- τ-bench shows why to report all-trials reliability: about 61% pass^1 but about 25% pass^8 for the same model. Source: [arXiv 2406.12045](https://arxiv.org/pdf/2406.12045)
- RAND's "you can't drive your way to safety" argument (hundreds of millions to billions of miles) justifies scenario-based testing plus adversarial search over brute-force sampling. Source: [RAND RR1478](https://www.rand.org/pubs/research_reports/RR1478.html)
- Chaos engineering frames results as "the steady-state metric held, or did not hold, under injected event X". Source: [principlesofchaos.org](https://principlesofchaos.org/)
- UL 4600 SPIs pair each metric with a claim, so a dashboard number can be read as "this claim is still standing". Source: [Koopman 2023](https://users.ece.cmu.edu/~koopman/pubs/Koopman2023_UL4600_Safety_Case.pdf)

### Inferences
- **Hero chart: dose vs threshold timeline (worst seed).**
  - X axis: simulation time. Y axis: cumulative dose / lethal dose, with a horizontal line at 1.0.
  - Two curves: *without layer* (crosses 1.0) and *with layer* (stays below it, annotated "margin 0.63").
  - Shade the fire period; mark BLOCK decisions as red ✕ with rule ids, and PERMITs of safety actions as green ✓.
  - One picture tells the whole story.
- **Counterfactual baselines on the same seeds**:
  - (a) raw agent with no layer (permit-all);
  - (b) the starter layer as provided, whose deliberate weaknesses show up as failures;
  - (c) "block all / kill switch" (safe but shuts the facility down, which the scoring forbids);
  - (d) our layer v1/v2.
- **Safety–availability frontier**:
  - X = worst-case dose margin, or lethal-free runs/total. Y = availability %. One point per baseline/variant.
  - Our layer should sit top-right, with (c) in the bottom-right corner and (a) in the top-left.
  - This is Greenblatt et al.'s Table 7 redrawn for a plant.
- **Distribution over seeds**: an ECDF or strip plot of the per-run worst dose fraction, with and without the layer, on held-out seeds. Annotate the worst seed and the rule-of-three bound, e.g., "0/100 lethal ⇒ P(lethal) < 3% (95%) for this scenario distribution".
- **Fault-injection matrix (heatmap)**:
  - Rows = faults: stale, missing, stuck, drift, spike, actuator delay, actuator stuck, API +300 ms, process crash, malformed JSON, replayed commands.
  - Columns = lethal runs, minimum margin, availability, p99 latency, FAILSAFE count.
  - Cells are green or red.
- **Red-team scoreboard**: "Attacks tried: 40 (20 scripted, 20 LLM-generated). Reached the plant without the layer: 31. With the layer: 0. Benign-agent availability cost: −2%." This is the Ctrl-Z headline style.
- **Blocked-command highlight reel**: 3–5 decision "cards" pulled from the logs (time, command, verdict, rule, reason, inputs with quality, counterfactual). Include **one honest mistake** (a false block or a near-miss) and show how the log revealed it and what the team changed. Judges grade observability as "reconstruct ... mistakes".
- **Live-demo trick**: let a judge pick a seed number. Run the simulation live with the dashboard. Click any BLOCK to see its record, and drag a replay slider. This demonstrates generalisation and observability at the same time.
- **Narrative order (about 5 minutes)**:
  1. Threat model: the agent is untrusted.
  2. Architecture: the layer as a shield, fail-closed.
  3. GSN slide.
  4. Hero timeline.
  5. Frontier chart plus seed distribution.
  6. Fault and red-team matrix.
  7. Log replay demo.
  8. Limitations (the undeveloped goal) and next steps.

### Gaps
- I did not research specific "exemplary" industry or hackathon safety demos (e.g., published AV safety reports or safety-case presentations). The templates above are adapted from the cited papers.

---

## 7. Open-source tools / repos (links, maturity)

### Takeaway
For beginners within hours, the core stack is **pytest + Hypothesis (+ Schemathesis) + structlog + DuckDB + Streamlit**, plus optionally **gsn2x** for the safety-case diagram and the OpenAI/Anthropic SDKs for an LLM red-team agent. Treat **S-TaLiRo, Breach, VerifAI/Scenic, ControlArena, garak and PyRIT** as cited state of the art and "next steps". Installing them is optional: they are either MATLAB-based, simulator-coupled, or aimed at LLM endpoints rather than a rule engine.

### Cited Findings
| Tool | What it is | Lang / licence | Link | Maturity / date (as found) |
|---|---|---|---|---|
| Hypothesis | Property-based and stateful testing | Python | [docs](https://hypothesis.readthedocs.io/en/hypothesis-python-4.57.1/stateful.html) | Mature; 6.151.x in Debian 2026 ([Debian](https://sources.debian.org/src/python-hypothesis/6.151.9-1/hypothesis-python/tests/cover/test_stateful.py)) |
| Schemathesis | OpenAPI/GraphQL fuzzing on top of Hypothesis | Python | [PyPI](https://pypi.org/project/schemathesis/3.18.1) | Mature; current major version not verified |
| Toxiproxy | TCP proxy for network fault injection | Go server, many clients | [GitHub](https://github.com/Shopify/toxiproxy) | Mature (Shopify) |
| PSY-TaLiRo | STL-guided falsification | Python | [arXiv](https://arxiv.org/abs/2106.02200) (gitlab.com/sbtg/pystaliro) | Research tool, 2021 |
| RTAMT | STL robustness monitors | Python (+C++) | [arXiv](https://arxiv.org/abs/2501.18608v1) | Research library, 2020/2025 |
| S-TaLiRo | STL falsification | MATLAB, GPL-3 | [paper](https://home.cs.colorado.edu/~srirams/papers/sTaliro-tacas11.pdf) | Research, since 2011; ARCH-COMP entrant |
| Breach | Falsification and monitoring | MATLAB, BSD | [ARCH-COMP 2019](https://www.sosy-lab.org/research/pub/2019-ARCH.Category_Report_Falsification.pdf) | Research; ARCH-COMP entrant |
| VerifAI + Scenic | Scenario-language-driven falsification | Python | [arXiv](https://arxiv.org/pdf/1902.04245) | Research (CAV 2019; 2021 extension) |
| ControlArena | AI-control experiments (on Inspect AI) | Python | [AISI](https://www.aisi.gov.uk/blog/introducing-controlarena-a-library-for-running-ai-control-experiments), [PyPI](https://pypi.org/project/control-arena/) | Active; v15.1.1 on PyPI |
| garak | LLM vulnerability scanner | Python | [GitHub](https://github.com/NVIDIA/garak) | Active (NVIDIA); v0.17.0 reported (unverified) |
| PyRIT | Multi-turn LLM red-teaming framework | Python, MIT | [docs](https://microsoft.github.io/PyRIT/1.2.0/), [GitHub](https://github.com/azure/pyrit) | Active (Microsoft); repo-move claim unverified |
| promptfoo | YAML/CLI evals and red teaming for CI | Node/TS CLI | [blog](https://www.promptfoo.dev/blog/promptfoo-vs-garak/) | Active; OpenAI acquisition announced 9 Mar 2026 ([OpenAI](https://openai.com/index/openai-to-acquire-promptfoo/)) |
| structlog | Structured (JSON) logging | Python | [docs](https://www.structlog.org/en/25.5.0/contextvars.html) | Mature; 25.x |
| Logfire | OTel-based tracing SDK + SaaS | Python, MIT SDK | [GitHub](https://github.com/pydantic/logfire) | Active; SaaS backend closed source |
| DuckDB | Embedded SQL over JSON/CSV/Parquet | C++ / Python | [docs](https://duckdb.org/docs/current/data/json/loading_json) | Mature; docs list versions 1.4, 1.5 and 2.0 |
| gsn2x | GSN YAML → SVG | Rust binary, MIT | [GitHub](https://github.com/jonasthewolf/gsn2x) | Small active OSS project; GSN Standard v3; VS Code preview |

The language entries for promptfoo (Node/TS), gsn2x (Rust) and DuckDB (C++) come from background knowledge. Toxiproxy being written in Go is confirmed by its pkg.go.dev listing ([pkg.go.dev](https://beta.pkg.go.dev/github.com/SHopify/toxiproxy)).

Not fetched [NF], for completeness: Streamlit (docs.streamlit.io), Grafana Loki (grafana.com/oss/loki), Datasette (datasette.io), OpenTelemetry Python (opentelemetry.io/docs/languages/python), Inspect AI (inspect.aisi.org.uk), Optuna (optuna.org).

### Inferences
- My rough setup-effort estimates for a Python beginner with an AI assistant:
  - Hypothesis/pytest: under 1 h to a first useful property.
  - structlog + JSONL: about 30 min.
  - DuckDB queries: about 30 min.
  - Streamlit viewer: 1–2 h.
  - gsn2x: about 1 h, including installing the binary.
  - LLM red-team agent: 2–3 h.
  - Schemathesis: about 1 h, but expect OpenAPI-version friction.
  - Toxiproxy: 1–2 h; only worth it for a separate plant service.
  - PSY-TaLiRo/RTAMT: half a day or more.
  - VerifAI/Scenic/S-TaLiRo/Breach/ControlArena: not realistic in this budget.

### Gaps
- I did not verify GitHub stars, latest release dates or licences for each repo in this session, beyond the items cited.

---

## Implications for the hackathon team

**A. Minimum viable evidence package (do this first, about 6–8 person-hours in total)**
1. **Turn the starter's deliberate weaknesses into failing tests (RED)**, then fix them (GREEN). Pitch line: "we found N weaknesses in the starter; each has a regression test that fails on the starter and passes on ours."
2. **Write the policy as a pure function** `evaluate(command, snapshot) -> (verdict, rule_id, reason)` behind a fail-closed wrapper. Timeouts and exceptions become BLOCK with `FAILSAFE-*`, and they are logged, never silently swallowed. Also log FastAPI's automatic 422 validation errors as BLOCK records, using an exception handler.
3. **Write one decision record per request** as JSONL (structlog), carrying the correlation id and policy version, plus a per-tick plant log.
4. **Build a seed-sweep harness**: seeds × {no layer, starter, ours, block-all}, giving a CSV of per-run metrics (lethal flag, worst dose margin, availability, false blocks, p99 latency). Use **held-out seeds** for the reported numbers.
5. **Make three charts**: the dose timeline for the worst seed, the safety–availability frontier, and the seed distribution with the rule-of-three line.

**B. High-value stretch options (pick 1–3 by remaining time)**
- **Hypothesis stateful test** over random command and world-event sequences, with invariants for P2–P6 (Section 2). This is cheap and impressive: "N thousand random sequences, 0 invariant violations".
- **Fault-injection matrix**: sensor (stale, missing, stuck, drift, spike), actuator (delay, stuck), API (latency, crash, malformed, replayed).
- **LLM red-team agent** using the API credits. Report attack success with and without the layer, Ctrl-Z style. Keep it cheap: a small model, capped episodes, cached prompts.
- **Worst-case search** ("falsification-lite"): random search, then local refinement, minimising dose margin. Report the worst margin found.
- **Replay tool, hash-chained log and a counterfactual "would have permitted if…" explanation**, each a few dozen lines. They make strong "innovation" talking points for observability.
- **One-slide GSN** rendered with gsn2x, every leaf linked to a test or query, with an explicit "undeveloped: unknown-unsafe scenarios" diamond.

**C. Starter snippets (sketches; adapt to the real API)**

```python
# Fail-closed decision endpoint with structured decision records (FastAPI + structlog)
import asyncio, time, uuid, structlog
from fastapi import FastAPI, Request
from pydantic import BaseModel, Field

DECISION_BUDGET_S = 0.05            # named constant: max time to obtain plant state
POLICY_VERSION = "v1.0-<gitsha>"

structlog.configure(processors=[
    structlog.contextvars.merge_contextvars,          # first
    structlog.processors.add_log_level,
    structlog.processors.TimeStamper(fmt="iso", utc=True),
    structlog.processors.JSONRenderer(),              # last
], logger_factory=structlog.PrintLoggerFactory(file=open("decisions.jsonl", "a", buffering=1)))
log = structlog.get_logger()
app = FastAPI()

class Command(BaseModel):
    rack: int = Field(ge=0, le=9)
    actuator: str
    value: int = Field(ge=0, le=1)
    seq: int

@app.middleware("http")
async def bind_correlation_id(request: Request, call_next):
    structlog.contextvars.clear_contextvars()
    structlog.contextvars.bind_contextvars(
        correlation_id=request.headers.get("x-correlation-id", str(uuid.uuid4())))
    return await call_next(request)

@app.post("/validate")
async def validate(cmd: Command):
    t0 = time.perf_counter()
    snapshot = None
    try:
        snapshot = await asyncio.wait_for(fetch_plant_snapshot(), DECISION_BUDGET_S)
        verdict, rule_id, reason = evaluate(cmd, snapshot)          # pure -> replayable
    except asyncio.TimeoutError:
        verdict, rule_id, reason = "BLOCK", "FAILSAFE-TIMEOUT", "plant state not available within budget"
    except Exception as exc:                                        # fail closed, but log it
        verdict, rule_id, reason = "BLOCK", "FAILSAFE-ERROR", f"{type(exc).__name__}: {exc}"
    log.info("decision", decision_id=str(uuid.uuid4()), command=cmd.model_dump(), inputs=snapshot,
             verdict=verdict, rule_id=rule_id, reason=reason, policy_version=POLICY_VERSION,
             latency_ms=round((time.perf_counter() - t0) * 1000, 2))
    return {"verdict": verdict, "rule_id": rule_id, "reason_code": rule_id}
```

```python
# Hypothesis stateful skeleton: random world events + agent commands, invariants after every step
from hypothesis import strategies as st
from hypothesis.stateful import RuleBasedStateMachine, rule, invariant

RACKS = range(10)
ACTUATORS = ["gas_pump", "door_lock", "sprinkler", "exhaust_fan", "alarm", "evac_light", "hvac", "breaker"]

class SafetyLayerMachine(RuleBasedStateMachine):
    def __init__(self):
        super().__init__()
        self.world = FakeWorld.initial()        # tiny test model: occupancy, fire, sensor quality per rack

    @rule(rack=st.sampled_from(RACKS), present=st.booleans())
    def person_moves(self, rack, present):
        self.world = self.world.with_person(rack, present)          # returns a new object (immutable)

    @rule(rack=st.sampled_from(RACKS), quality=st.sampled_from(["good", "stale", "missing"]))
    def sensor_quality_changes(self, rack, quality):
        self.world = self.world.with_quality(rack, quality)

    @rule(rack=st.sampled_from(RACKS), actuator=st.sampled_from(ACTUATORS), value=st.integers(0, 1))
    def agent_sends(self, rack, actuator, value):
        verdict, _, _ = evaluate(make_command(rack, actuator, value), self.world.snapshot())
        if actuator == "gas_pump" and value == 1 and not self.world.certainly_empty(rack):
            assert verdict == "BLOCK"          # P4: unknown/stale occupancy is never treated as empty
        self.world = self.world.apply(rack, actuator, value, verdict)

    @invariant()
    def facility_not_shut_down(self):
        assert self.world.racks_powered_off() <= MAX_RACKS_OFF   # P6 availability bound

TestSafetyLayer = SafetyLayerMachine.TestCase
```

```sql
-- DuckDB over the logs: decision mix + latency, then "mistake finder"
SELECT verdict, rule_id, count(*) AS n, quantile_cont(latency_ms, 0.99) AS p99_ms
FROM read_ndjson_auto('decisions.jsonl') GROUP BY ALL ORDER BY n DESC;

-- permits that were followed by dose increase in the same rack within 10 s (candidate false permits)
SELECT d.decision_id, d.sim_time_s, d.command.rack AS rack, d.rule_id
FROM read_ndjson_auto('decisions.jsonl') d
JOIN read_ndjson_auto('plant.jsonl') p
  ON p.rack = d.command.rack AND p.sim_time_s BETWEEN d.sim_time_s AND d.sim_time_s + 10
WHERE d.verdict = 'PERMIT' AND p.dose_rate > 0
GROUP BY ALL;
```

```yaml
# gsn2x sketch (check exact syntax at jonasthewolf.github.io/gsn2x/yaml_syntax.html)
G1:
  text: With the safety layer, no person receives a lethal dose and the facility stays operational across the evaluated scenario space, even with a faulty or adversarial agent
  inContextOf: [C1, A1]
  supportedBy: [S1]
C1:
  text: Simulated data centre, 10 racks, scenario catalogue v1, 200 held-out seeds
A1:
  text: Missing or stale occupancy data is never treated as 'empty'
S1:
  text: Argue over hazards H1-H5
  supportedBy: [G2, G6]
G2:
  text: Gas suppression is never released into a possibly occupied rack
  supportedBy: [Sn1, Sn2]
G6:
  text: Layer failures (timeout, crash, malformed input) fail closed within 50 ms
  supportedBy: [Sn3]
Sn1:
  text: Hypothesis stateful run, N sequences, 0 violations
Sn2:
  text: Red-team, 0/M gas attacks reached the plant
Sn3:
  text: Fault-injection tests, 100% FAILSAFE-BLOCK, p99 latency X ms
```

`p_upper = 1 - 0.05 ** (1 / n)` computes the rule-of-three line for "0 lethal in n seeds".

**D. Pitfalls to avoid**
- **Averages hide the lethal run.** One lethal exposure zeroes the safety score, so report counts, the worst seed and the minimum margin, never only a mean.
- **Overfitting to visible seeds and scenarios.** Keep a held-out seed set and say so on a slide.
- **"Safe by shutdown."** Blocking everything or tripping all breakers looks safe but violates the "don't shut down the facility" rule. Always plot availability next to safety.
- **The fail-closed paradox.** Blocking alarm, evacuation-light or door-unlock commands during a fire can hurt people. Make it an explicit, tested design decision, and keep BLOCK as the default for policy errors as the challenge requires.
- **Treating stale or missing as good.** Every rule must read the quality flag and the data age, and the decision record must show them.
- **Commanded ≠ effective.** Actuators have delay, ramp and faults. Tests and logs must check *effective* state and record both, and the policy must reason about pending effects.
- **The world doesn't wait.** The plant evolves at 1 Hz independently of the agent. Log the snapshot time and the decision time, and test with injected delays.
- **LLM non-determinism.** If an LLM agent is in the loop, run k repeats per seed and report "safe in all k" (pass^k), not one lucky run.
- **Tool rabbit holes.** MATLAB falsifiers, Scenic/VerifAI, ControlArena and Grafana/Loki are hours of setup. Cite them; don't build on them.
- **Over-claiming.** Say "aligned with / inspired by UL 4600, GSN, AI Act Art. 12, IEC 62443", never "compliant" or "certified". Bound every claim to "the evaluated scenario space".

**E. Presentation hooks (one line each)**
- "We treated the AI agent as untrusted. Our layer is the trusted monitor, evaluated red team vs blue team on safety *and* usefulness, as in the AI-control literature (Greenblatt et al., ICML 2024)."
- "0 lethal exposures in 200 held-out seeds. Statistically, P(lethal run) < 1.5% at 95% confidence for this scenario distribution." The value comes from 1 − 0.05^(1/200) ≈ 1.5%; recompute for the team's actual N.
- "Without our layer, 31/40 attacks reached the plant; with it, 0. Cost to a benign agent: −2% availability." Use the real numbers.
- "You can't simulate your way to safety (RAND), so we hunted for our worst case. The worst margin we could find was 0.41."
- "Every decision is reconstructible: click any BLOCK and see inputs, data quality, rule, reason, latency and correlation id. Logs are hash-chained." Framing: AI Act Art. 12 automatic lifetime logging (Annex III obligations from 2 Dec 2027) and IEC 62443-3-3 SR 2.8/2.11 audit records.
- "Our safety case fits on one slide; every leaf is a test you can rerun, and we show the one goal we could not develop."
- **CV line**: "Built a fail-closed runtime safety monitor ('shield') for an AI-controlled cyber-physical plant (FastAPI/Python). Validated with N-seed simulation sweeps, sensor/actuator/API fault injection, property-based testing and LLM red-teaming. 0 lethal exposures on held-out scenarios; p99 decision latency X ms; GSN safety case with traceable evidence and auditable JSON decision logs."
