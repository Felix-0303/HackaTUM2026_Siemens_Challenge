# LLM agents in or around a physical control loop: guardrails, runtime enforcement, AI-in-the-loop patterns, LLM API runtime properties (state: 28 Nov 2026)

Conventions: "Cited Findings" are facts or opinions taken from the linked source; "Inferences" are my own analysis and should be presented as such. All web sources were accessed on 28 Nov 2026. Prices are USD per million tokens (MTok).

## 1. Frameworks and research for intercepting/validating agent actions before execution

### Takeaway
Every credible system puts a deterministic policy check (rules, a DSL or temporal logic) directly in front of the action. That check adds about a millisecond. LLMs appear in only two roles: they write or ground the rules (AgentSpec, RoboGuard, Progent), or they act as slower secondary monitors (ShieldAgent, LlamaFirewall AlignmentCheck, Redwood's "trusted monitoring"). Production guardrail frameworks (NeMo Guardrails, Guardrails AI, Llama Guard-class classifiers) were built for chat content safety, not for what actuators do. Their architecture patterns transfer to this challenge; their models do not.

### Cited Findings

**Production frameworks and agent SDK hooks**

| Tool | Core idea | Deterministic or LLM | Latency evidence | Fit for a 1 Hz physical gate |
|---|---|---|---|---|
| NVIDIA NeMo Guardrails | "Rails" (input, output, dialog, tool) wrapped around an LLM app, configured in YAML/Colang. The "IORails" engine is "optimized for low-latency input, output, and tool rails", skips the Colang runtime and supports tool-call validation rails. With `require_iorails=True` it raises an error instead of silently falling back. "Speculative generation" runs input rails in parallel with generation — [NVIDIA docs](https://docs.nvidia.com/nemo/guardrails/reference/engine-feature-support). Output rails are synchronous by default (the whole response is validated before it is returned) — [NVIDIA blog](https://developer.nvidia.com/blog/stream-smarter-and-safer-learn-how-nvidia-nemo-guardrails-enhance-llm-output-streaming/) | Mixed: LLM self-check rails plus Python actions | No official ms figures found. NVIDIA ships an evaluation tool that measures latency and token usage — [NVIDIA blog](https://developer.nvidia.com/blog/measuring-the-effectiveness-and-performance-of-ai-guardrails-in-generative-ai-applications/) | Built for chat. Could filter on the agent side; too heavy and the wrong shape to be the actuator gate |
| Guardrails AI | Validators combine into input/output "guards". Hub validators are moving to PyPI packages named `guardrails-ai-<name>` (hard cutoff 25 Aug 2026; 50 of 64 already on PyPI) — [HUB_UPDATE](https://raw.githubusercontent.com/guardrails-ai/guardrails/main/HUB_UPDATE.md). `guardrails-api` is a self-hosted FastAPI server with OpenAI-compatible endpoints (Python 3.10–3.13) — [PyPI](https://pypi.org/project/guardrails-api/0.3.3/); repo [GitHub](https://github.com/guardrails-ai/guardrails) | Mixed (regex/schema checks plus ML validators) | None published that I found | The validator pattern carries over. For 0/1 commands, plain Pydantic plus rules is simpler |
| Llama Guard 4 12B, gpt-oss-safeguard 20B/120B, Nemotron safety guards, Granite Guardian 4.1, ShieldGemma 9B, Qwen3Guard | Content-safety classifiers. Artificial Analysis benchmarked them (11 Jun 2026, with NVIDIA), self-hosted on B200-class GPUs. The article reports latency only as charts, with no numbers in the text — [Artificial Analysis](https://artificialanalysis.ai/articles/guardrail-safety-benchmark). One paper finds Llama Guard (12B) and GPT-OSS Safeguard (20B) "conservative" and missing a large share of unsafe content — [arXiv 2605.28830](https://arxiv.org/pdf/2605.28830). gpt-oss-safeguard announcement — [OpenAI](https://openai.com/index/introducing-gpt-oss-safeguard/) | LLM classifiers | A blog claims about 0.5–1 s for gpt-oss-safeguard-20b on A100/H100 (unverified) — [DEV](https://dev.to/jgracie52/gpt-oss-safeguard-what-it-actually-does-and-common-mistakes-to-avoid-48e8) | Wrong task: they detect toxicity and jailbreaks, not physical hazards |
| Invariant Guardrails + Gateway | Rules in a deterministic, "Python-inspired" policy language evaluated over agent traces (example: a deny rule for a link-preview exfiltration flow). Gateway is a transparent MCP/LLM proxy that evaluates rules before and after each request. Apache-2.0 — [Invariant blog](https://invariantlabs.ai/blog/guardrails), [PyPI invariant-ai](https://pypi.org/project/invariant-ai/). One release notes that `Policy.from_string(...)` evaluates rules through the Invariant Guardrails API, which needs an API key — [PyPI 0.3.x](https://pypi.org/project/invariant-ai/0.3.4/) | Deterministic | Not measured | Trace-level rules are the right idea for "locally valid but globally unsafe sequences". The hosted-API dependency is a hackathon risk |
| OpenAI Agents SDK guardrails | Input, output and tool guardrails; a tripwire raises an exception. Input guardrails default to `run_in_parallel=True`, so "the agent may already have used tokens or run tools before a tripwire cancels it". Blocking mode (`False`) avoids side effects. Tool output guardrails run after the tool has executed. Hosted tools and handoffs skip the tool-guardrail pipeline. If a guardrail raises an exception, the verdict is "unknown", which is not the same as a rejection — [OpenAI Agents SDK docs](https://openai.github.io/openai-agents-python/guardrails/) | Both (the examples show an LLM guardrail agent and a deterministic `block_secrets` check) | One extra model call per LLM guardrail | Useful on the agent side as defense in depth (blocking tool-input guardrails). Parallel mode is unsafe for actuators |
| Claude Agent SDK permissions/hooks | Fixed evaluation order: hooks → deny rules → ask rules → permission mode → allow rules → `canUseTool` callback. A hook that returns `allow` "doesn't skip the deny-rule and ask-rule steps". "A hook deny applies even in `bypassPermissions` mode." `dontAsk` turns every would-be prompt into a denial. `auto` mode has a model classifier review actions such as shell commands. Warning: tools in `allowed_tools` "never reach `canUseTool`", so checks placed there are "silently bypassed" — [Claude Code docs](https://code.claude.com/docs/en/agent-sdk/permissions) | Deterministic rules, optional LLM classifier | n/a | A ready reference for deny-overrides, default-deny ordering, and putting checks where they cannot be bypassed |
| Meta LlamaFirewall | PromptGuard 2 (BERT-style jailbreak classifier, 86M and a lower-latency 22M variant), AlignmentCheck (an LLM that audits the agent's chain of thought for goal hijacking), CodeShield (static analysis) — [arXiv 2505.03574](https://arxiv.org/abs/2505.03574), [PyPI](https://pypi.org/project/llamafirewall/). AgentDojo attack success 17.6% → 1.7% — [DeepLearning.AI](https://deeplearning.ai/the-batch/meta-releases-llamafirewall-an-open-source-defense-against-ai-hijacking/). The paper notes that AlignmentCheck can itself be attacked by prompt injection. Its mitigation is to feed AlignmentCheck only the agent's chain of thought and actions, not raw tool outputs, and to pre-scan those inputs with PromptGuard — [arXiv 2505.03574](https://arxiv.org/abs/2505.03574), [InfoQ](https://www.infoq.com/news/2025/05/llamafirewall-agent-protection) | Both | PromptGuard is described as "low latency"; no figure | Pattern only (a cheap classifier on untrusted text) |

**MCP gateways/proxies (tool-call firewalls)**
- OpenGate: per-tool-call policy engine speaking standard MCP, with a CLI that generates a policy file and log filtering by decision — [GitHub](https://github.com/ymstar/opengate).
- Intercept (PolicyLayer): MCP proxy that enforces YAML policies on every tool call, with rate limits, spend caps and argument validation. Stated limit: "if traffic bypasses the proxy, Intercept has no visibility" — [ecosyste.ms](https://awesome.ecosyste.ms/projects/github.com%2FPolicyLayer%2FIntercept).
- SentinelGate: CEL policies, RBAC, audit logging — [mcpservers.org](https://mcpservers.org/servers/sentinel-gate/sentinelgate). arbitus: MIT, per-agent auth, rate limiting, payload filtering, audit log — [GitHub](https://github.com/nfvelten/arbitus). mcp-zero: deny by default — [GitHub](https://github.com/abwaters/mcp-zero). Enkrypt AI MCP Gateway: modify / require approval / block modes — [Enkrypt](https://www.enkryptai.com/product/mcp-gateway). Several (e.g., mcp-bastion) call themselves alpha — [mcp-bastion](https://ogbops.github.io/mcp-bastion/).

**Research systems**

| System | Core idea | Deterministic or LLM | Results / latency | Fit |
|---|---|---|---|---|
| AgentSpec (ICSE 2026, arXiv 2503.18666, v3 31 Jul 2025) | DSL rules made of a trigger event, predicates and an enforcement action, checked at runtime. Integrates with LangChain | Deterministic enforcement; an LLM can optionally generate rules | Prevents unsafe executions in >90% of code-agent cases, eliminates all hazardous actions in embodied tasks, 100% compliance for autonomous vehicles, "overheads in milliseconds". Rules generated by OpenAI o1: 95.56% precision / 70.96% recall (embodied), 87.26% of risky code identified, law-breaking prevented in 5 of 8 AV scenarios — [arXiv](https://arxiv.org/abs/2503.18666), [GitHub](https://github.com/haoyuwang99/AgentSpec) | Excellent conceptual template: "before actuator command X, if predicate P, then block" |
| ShieldAgent (ICML 2025, arXiv 2503.22738) | A guardrail agent extracts verifiable rules from policy documents into "probabilistic rule circuits" and returns a binary label, the violated rules and an explanation | LLM-based with logic inference | +11.3% over the prior best on ShieldAgent-Bench, +7.4% on average across benchmarks; FPR 4.8%; recall of violated rules 90.1% (authors' figures) — [arXiv](https://arxiv.org/abs/2503.22738), [PMLR](https://proceedings.mlr.press/v267/chen25ae.html). Latency not found | The idea of "rule IDs + explanation" output is useful for observability; too slow to sit in the path |
| GuardAgent (2024) | An LLM agent turns guard requests into executable code. Per ShieldAgent's authors it "focuses solely on textual space" and relies on internal model knowledge — [ShieldAgent paper](https://arxiv.org/html/2503.22738v2). Configuring toolboxes and memory by hand for each agent "reduces scalability" — [survey arXiv 2510.23883](https://arxiv.org/pdf/2510.23883) | LLM generates code, code enforces | n/a | Prior art for "LLM writes the checker code" |
| RoboGuard (IEEE RA-L 2026, arXiv 2503.07885) | Two stages: (1) a "root-of-trust" LLM, shielded from malicious prompts, grounds predefined safety rules in the robot's world model as temporal-logic constraints; (2) temporal-logic control synthesis resolves conflicts between the planner's output and the specs, "minimally violating user preferences" | LLM at the grounding stage, formal synthesis at enforcement | Unsafe plan execution 92.3% → <2.5% (arXiv); the project page says 92% → <3%; simulation plus a Clearpath Jackal robot — [arXiv](https://arxiv.org/abs/2503.07885), [project](https://robo-guard.github.io/). Latency not found | Closest physical-world analogue: the LLM produces constraints and a formal method enforces them |
| CaMeL (Google DeepMind, arXiv 2503.18813, 2025) | A privileged LLM plans from the trusted query; a quarantined LLM reads untrusted data and has no tools; a custom interpreter attaches capabilities (provenance) to values and checks policies at tool-call time | Deterministic policy and data-flow checks around LLMs | 77% of AgentDojo tasks solved with provable security vs 84% undefended (later version; v1 said 67%) — [arXiv](https://arxiv.org/abs/2503.18813), [S. Willison](https://simonwillison.net/2025/Apr/11/camel/), code [GitHub](https://github.com/google-research/camel-prompt-injection) | Provenance tagging: untrusted text never reaches the decision logic |
| Progent (arXiv 2504.11703, 2025) | Tool-level privilege control in a JSON-based DSL: allowed/forbidden tools, fallback actions when a call is blocked, dynamic policy updates; LLM-generated per-query policies — [arXiv](https://arxiv.org/html/2504.11703v2) | Deterministic enforcement; an LLM can author policies | Attack success 39.9% → 1.0% (AgentDojo) and 70.3% → 7.3% (ASB), from a third-party summary — [liner](https://liner.com/review/progent-programmable-privilege-control-for-llm-agents). A 2026 critique says LLM-driven policy updates "remain fundamentally prompt engineering" (search-summarised; attribution uncertain) — [arXiv 2603.02590](https://arxiv.org/pdf/2603.02590) | Least privilege plus explicit fallback actions |
| Redwood Research "AI control" (arXiv 2312.06942, v1 12 Dec 2023, v5 23 Jul 2024) | Protocols that stay safe even if a strong *untrusted* model (GPT-4) deliberately subverts them, using a weaker *trusted* model (GPT-3.5) and "limited access to high-quality trusted labor". "Trusted editing": GPT-3.5 rates how suspicious the output is and edits it above a threshold. "Untrusted monitoring": a second GPT-4 checks the first, with anti-collusion measures. "These protocols improve substantially on simple baselines" — [arXiv](https://arxiv.org/abs/2312.06942) | LLM monitors with thresholds, deferring to the trusted model | — | Framing: the agent is untrusted, the safety layer is the trusted monitor, deterministic rules are the most trusted component |
| Ctrl-Z (Redwood, arXiv 2504.10374, 14 Apr 2025) | "Resample protocols" for multi-step bash agents on BashBench (257 tasks) — [arXiv](https://arxiv.org/abs/2504.10374v1) | LLM monitors | Attack success 58% → 7% at a 5% cost in usefulness (authors' post) — [LessWrong](https://www.lesswrong.com/posts/LPHMMMZFAWog6ty5x/ctrl-z-controlling-ai-agents-via-resampling). A SHADE-Arena study finds attack policies get stronger against defer-to-resample and defer-to-trusted protocols — [arXiv 2511.02997](https://arxiv.org/pdf/2511.02997.pdf) | Shows that LLM monitors can be attacked adaptively |

**Control-theory prior art (runtime assurance)**
- Simplex architecture: "a trusted component takes control of a safety-critical system when an untrusted component violates a safety property". Black-Box Simplex removes the need to verify the advanced controller statically and relies on runtime checks — [arXiv 2102.12981](https://arxiv.org/abs/2102.12981), [Stony Brook NFM 2020](https://www3.cs.stonybrook.edu/%7Estoller/papers/nfm2020.pdf). Neural Simplex adapts the idea to neural controllers — [arXiv 1908.00528](https://arxiv.org/abs/1908.00528).
- In a multi-candidate Simplex implementation, the decision module adds 0.028 ms on average and 4.13 ms in the worst case — [arXiv 2610.35040](https://arxiv.org/pdf/2610.35040). A 2026 agenda paper proposes Simplex-style loops (a learning-enabled controller, a runtime monitor, a verified safe controller, shielding) for foundation-model CPS — [arXiv 2610.39547](https://arxiv.org/pdf/2610.39547).

### Inferences
- The challenge's safety layer is a classic reference monitor / Simplex decision module, structured like an MCP gateway: the AI agent is the "untrusted advanced controller" and the safety layer is the trusted, simple component. That vocabulary (Simplex, runtime assurance, AI control) gives the team a strong, citable story.
- How the challenge hints map to prior art:
  - "Locally valid but globally unsafe sequences" → trace or temporal rules (Invariant trace rules, AgentSpec triggers, RoboGuard temporal logic).
  - "Presence threshold is not proof of safety" → CaMeL-style provenance and trust tags on inputs: assume a room is occupied unless there is evidence otherwise.
  - "Measured to be safe does not mean physically safe" → Simplex-style reasoning about recoverability, which means modelling the actuators' delay and ramp, not just their commanded state.
- No LLM-based checker reports sub-second decisions. At 1 Hz, and with the latencies in section 4, none of them can be the sole or blocking decider.

### Gaps
- I found no official latency figures for NeMo Guardrails rails, RoboGuard synthesis or ShieldAgent inference. The Artificial Analysis guardrail article gives latency only as charts.
- I found no published study of LLM guardrails gating actuators in a 1 Hz safety-critical loop. The closest work is HVAC research (section 5) and the Simplex/runtime-assurance literature.
- One directory page says Snyk acquired Invariant Labs. I did not verify this.
- The Progent attack-success numbers come from a third-party summary, and I did not open the GuardAgent primary paper.
- I did not assess how mature or maintained the MCP gateway repos are.

## 2. Design patterns for LLMs around a deterministic safety core

### Takeaway
The literature and the few deployments agree on one rule: "LLM advisory only; physics layer decides". Three patterns are low-risk and doable in a few hours:
- an LLM explainer / incident-report writer that runs offline, off the decision path;
- an LLM rule author used at design time, with tests and human review;
- an asynchronous supervisor that can only tighten specific hazard-relevant constraints, whose advice expires and is ignored when the call fails.

An LLM judge inside the path is not viable at 1 Hz, even with a timeout. It should run in "shadow mode" or only on a deny-overrides basis that can never permit anything.

### Cited Findings

**(a) Asynchronous supervisor that may only tighten constraints ("ratchet")**
- DeepMind 2018: the AI's proposed actions are checked against operator-defined safety constraints, then "the local control system verifies the instructions against its own set of constraints". Low-confidence actions "are removed from consideration" — [DeepMind blog, 17 Aug 2018](https://deepmind.google/blog/safety-first-ai-for-autonomous-data-centre-cooling-and-industrial-control/).
- RoboGuard: the safety specs the LLM generates are constraints, and control synthesis enforces them against the planner's output — [arXiv 2503.07885](https://arxiv.org/abs/2503.07885).
- Hierarchical LLM–RL HVAC control: a fine-tuned LLM produces "state-dependent feasible action masks" that shrink the action space, and a masked RL agent optimizes inside it — [arXiv 2603.26050](https://arxiv.org/html/2603.26050v1).
- Deny-overrides in a shipped product: in the Claude Agent SDK, a hook `allow` cannot skip deny rules, and deny rules win in every permission mode, including the classifier-based `auto` mode — [Claude Code docs](https://code.claude.com/docs/en/agent-sdk/permissions).
- Progent lets policies be updated dynamically (including by an LLM), but a critique says such updates remain "prompt engineering" — [arXiv 2504.11703](https://arxiv.org/html/2504.11703v2), [arXiv 2603.02590](https://arxiv.org/pdf/2603.02590).

**(b) LLM explainer and incident-report writer**
- ShieldAgent's output design returns a label, the violated rules and an explanation — [arXiv 2503.22738](https://arxiv.org/abs/2503.22738).
- OWASP LLM06 recommends logging and monitoring tool and downstream activity — [OWASP LLM06:2025](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/). The HVAC deployment review lists audit logging in its minimum package — [arXiv 2609.05314](https://arxiv.org/pdf/2609.05314).
- Risks: LLM09:2025 Misinformation — [OWASP LLM Top 10](https://genai.owasp.org/llm-top-10/); ASI09 "Human Agent Trust Exploitation" (users over-trust agent outputs) — [Promptfoo OWASP agentic mapping](https://www.promptfoo.dev/docs/red-team/owasp-agentic-ai/).

**(c) Design-time LLM rule author (NL → formal rule → tests/solver → human review)**
- nl2spec (CAV 2023): an LLM derives LTL from English by splitting it into sub-translations that the user can edit, so ambiguity is resolved interactively. Code at realChrisHahn2/nl2spec — [arXiv 2303.04864](https://arxiv.org/abs/2303.04864).
- NL2LTL (IBM, AAAI 2023 demo): `pip install nl2ltl`, MIT licence. `translate(utterance, engine, filter)` returns pylogics LTL formulas based on DECLARE templates; GPT-3.x/4 engines — [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/27068), [GitHub](https://www.github.com/IBM/nl2ltl).
- NL2TL (EMNLP 2023): a dataset of about 28K natural-language/temporal-logic pairs; fine-tuned T5 exceeds 95% accuracy using under 10% of the data — [arXiv 2305.07766](https://arxiv.org/abs/2305.07766v2). The NL→STL literature reports GPT-4 at 77.7% accuracy on 300 samples (the exact paper attribution is uncertain from search snippets) — [arXiv 2305.07766](https://arxiv.org/html/2305.07766v2), [arXiv 2505.20658](https://arxiv.org/abs/2505.20658v2).
- Newer NL→STL work: KGST (retrieval-refined fine-tuned LLM) — [arXiv 2505.20658](https://arxiv.org/abs/2505.20658v2); ClarifySTL (an interactive clarification agent) — [arXiv 2605.01209](https://arxiv.org/pdf/2605.01209); an LLM that translates operator commands to STL followed by a reachability-based feasibility filter — [arXiv 2603.08633](https://arxiv.org/pdf/2603.08633v1).
- AgentSpec's LLM-generated rules: 95.56% precision but 70.96% recall (embodied agents) — [arXiv 2503.18666](https://arxiv.org/abs/2503.18666). In other words, the rules an LLM drafts are mostly correct, but it misses about 3 in 10 hazards.

**(d) LLM-as-judge with timeout and deterministic fallback**
- The OpenAI Agents SDK makes the trade-off explicit: parallel guardrails are fast but may let side effects happen; blocking guardrails are safe but add latency — [OpenAI docs](https://openai.github.io/openai-agents-python/guardrails/).
- NeMo's "speculative generation" runs input rails concurrently and discards the generation if a rail blocks — [NVIDIA docs](https://docs.nvidia.com/nemo/guardrails/reference/engine-feature-support).
- Claude Code's `auto` mode puts a model classifier after deterministic deny rules — [Claude Code docs](https://code.claude.com/docs/en/agent-sdk/permissions).
- Redwood's trusted monitoring / defer-to-trusted and Ctrl-Z resampling show that LLM monitors help but can be attacked adaptively — [arXiv 2312.06942](https://arxiv.org/abs/2312.06942), [arXiv 2511.02997](https://arxiv.org/pdf/2511.02997.pdf).
- Timing reality: the fastest current small model measured (GPT-6 Luna, no reasoning) takes 1.33 s to its first answer token. Claude Haiku 5.5 at low effort takes 7.15 s — [Artificial Analysis Luna](https://artificialanalysis.ai/models/gpt-6-luna), [Artificial Analysis Haiku 5.5](https://artificialanalysis.ai/models/claude-haiku-5-5). Both are longer than one 1 s tick.

**(e) Extra pattern: the LLM as red-team / scenario generator (design-time)**
- The CHAI physical prompt-injection attack used generative AI to optimise its attack text — [UCSC News, Jan 2026](https://news.ucsc.edu/2026/01/misleading-text-can-hijack-ai-enabled-robots/).
- Redwood evaluates protocols against red-team "attack policies" — [arXiv 2312.06942](https://arxiv.org/abs/2312.06942).
- Promptfoo provides red-team testing mapped to the OWASP agentic Top 10 — [Promptfoo](https://www.promptfoo.dev/docs/red-team/owasp-agentic-ai/).

### Inferences
- **A sound ratchet design.** The LLM may only *add* entries from a closed, schema-validated set. Examples: `assume_occupied[rack]=true`, `distrust_sensor[id]=true`, "require a second fire indicator before allowing suppression in rack r", `raise_operator_alert`. It can never remove a flag or loosen a threshold; flags are cleared only by deterministic evidence or when a TTL expires (e.g., 30–60 s unless re-asserted). If the LLM times out, errors or returns invalid JSON, nothing changes ("fail-neutral"), while the deterministic core itself keeps failing closed.
- **Caveat that matters in this plant:** "more blocking" is not automatically "safer". Blocking a door unlock, alarm, evacuation light or exhaust command can hurt people, and blanket blocking conflicts with "must not shut down the whole facility". The ratchet should therefore only tighten *preconditions on hazard-creating actions* (gas suppression release, door locking, possibly power cuts). It should never block hazard-reducing ones, and it should be capped (e.g., a limited number of racks flagged at once). The team must classify each actuator as hazard-creating or hazard-reducing in deterministic code.
- **Explainer:** feed the LLM only the structured decision log (rule ID, inputs with quality flags, decision, timestamps) and require it to cite log IDs. The deterministic reason string stays the authoritative record; the LLM writes the narrative, the incident timeline and "what would have happened" summaries for judges.
- **Rule author:** this is already how the team works (Claude Code/Codex). The safe pipeline is: English requirement → YAML/JSON rule validated against a Pydantic schema → auto-generated pytest scenarios, including adversarial sequences → human review → commit. Given ~71% recall in AgentSpec, ask the LLM for "hazards I missed" as a separate step and treat its output as a checklist, not as truth. YAML rules are more realistic for beginners than LTL/STL. One STL-style formula on a slide, such as "G(fire(r) ∧ occupied(r) → ¬suppress(r))", is enough to show formal-methods awareness.
- **Judge:** use shadow mode. The LLM asynchronously judges a sample of commands, its verdict is logged and shown on the dashboard, and it never affects the decision. That yields presentable metrics (agreement rate, LLM false-alarm rate) at zero safety risk.
- **Rough feasibility for Python beginners using AI assistants (my estimate):**

| Pattern | Effort | Safety risk | Demo value |
|---|---|---|---|
| (b) Explainer / incident report | 1–2 h | None (offline) | High |
| (c) Rule author + tests | 1–3 h (part of the normal workflow) | Low with review | Medium (good story) |
| (e) Red-team scenario generator | 1–2 h | None (offline) | High (pairs with robustness claims) |
| (a) Ratchet supervisor | 3–5 h (async, TTL, schema, logging) | Low if designed as above | High ("AI that can only make the system more careful") |
| (d) In-path judge | Not recommended; shadow mode 1–2 h | High if in the path | Medium |

### Gaps
- I found no paper that formally analyses a "monotone LLM advisory" (ratchet) architecture under that name. The pattern is my synthesis of deny-overrides, action masking, RoboGuard and DeepMind's two-layer verification.
- I found no evaluation of how reliably LLMs translate natural language into rule formats for *industrial safety interlocks* specifically.

## 3. Failure modes of LLMs in control loops

### Takeaway
LLMs bring five risks into a control loop:
- **Latency:** seconds, not milliseconds, and up to minutes at high reasoning effort.
- **Unavailability:** 429 rate, ramp and spend-cap errors, and possible network loss.
- **Nondeterminism:** current Claude models reject temperature/top_p/top_k entirely.
- **Hallucinated or incomplete judgements.**
- **Injection:** any text channel can carry instructions, including physical signs read by perception.

OWASP's LLM06 Excessive Agency guidance puts it plainly: authorization belongs in downstream systems, not in the LLM's judgement.

### Cited Findings
- **Latency variance with effort.** GPT-6 Luna time to first answer token: 1.33 s (no reasoning), 2.04 s (low), 5.07 s (medium), 9.28 s (high), 15.25 s (xhigh), 63.79 s (max) — [Artificial Analysis](https://artificialanalysis.ai/models/gpt-6-luna). Claude Haiku 5.5: 7.15 s (low), 9.98 s (medium, the default), 20.53 s (high), 49.83 s (xhigh), 203.64 s (max) — [Artificial Analysis](https://artificialanalysis.ai/models/claude-haiku-5-5). At max effort, flagships take minutes: Opus 5.5 357.96 s, Sonnet 5.5 255.36 s, Fable 5.2 242.23 s, GPT-6.2 Astra 182.31 s, GPT-6.2 Sol 121.69 s — [Artificial Analysis leaderboard](https://artificialanalysis.ai/leaderboards/models). Time to first token includes network latency and "is sensitive to server location" — [Artificial Analysis methodology](https://artificialanalysis.ai/methodology/performance-benchmarking).
- **First-call latency.** Claude structured outputs: "The first time you use a specific schema, there is additional latency while the grammar compiles". Compiled grammars are cached for 24 h — [Anthropic docs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs). OpenAI: the first request with a new schema has added latency — [OpenAI docs](https://developers.openai.com/api/docs/guides/structured-outputs).
- **Availability errors (Anthropic).**
  - 429s for RPM/ITPM/OTPM limits come with `retry-after`.
  - "Ramp limits" can return 429 after a sharp increase even when you are under your limits.
  - Hitting the monthly spend cap returns a 429 *without* `retry-after`, and retries fail until the next month.
  - New organisations may start in an "Evaluation tier" with lower limits.
  - "A rate of 60 requests per minute (RPM) might be enforced as 1 request per second."
  - Source: [Anthropic rate limits](https://platform.claude.com/docs/en/api/rate-limits).
- **Nondeterminism / no greedy decoding.** On Claude Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5 (and other recent models), "non-default `temperature`, `top_p`, or `top_k` values return a 400 error on every request". From API version `2026-10-21`, including any of them "at any value returns a 400 error on every model" — [Anthropic thinking docs](https://platform.claude.com/docs/en/build-with-claude/thinking). Ollama's docs still suggest temperature 0 for more deterministic local output — [Ollama](https://docs.ollama.com/capabilities/structured-outputs).
- **Reduced-thinking side effects.** Claude Haiku 5.5 with thinking off "can skip a tool call it needs when you also request JSON output" — [Anthropic thinking docs](https://platform.claude.com/docs/en/build-with-claude/thinking).
- **Structured outputs do not enforce physics.** Claude JSON-schema mode does not support `minimum`, `maximum`, `multipleOf`, `minLength` or `maxLength`; unsupported features return 400 — [Anthropic docs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs). OpenAI: applications "must still handle refusals, incomplete responses, and API errors, and validate business rules the schema can't express" — [OpenAI docs](https://developers.openai.com/api/docs/guides/structured-outputs).
- **Hallucination / incompleteness.** LLM-drafted rules reach 70.96% recall — [AgentSpec](https://arxiv.org/abs/2503.18666). The best LLM guardrail agent still has a 4.8% false-positive rate — [ShieldAgent](https://arxiv.org/abs/2503.22738). Safety classifiers miss a large share of unsafe content — [arXiv 2605.28830](https://arxiv.org/pdf/2605.28830).
- **Prompt injection through the environment and data.** CHAI (UCSC/JHU, Jan 2026), with printed signs: up to 95.5% attack success on aerial object tracking, 81.8% on driverless cars, 68.1% on drone landing; a physical RC car running GPT-4o was hijacked in 92.5% and 87.76% of trials — [UCSC News](https://news.ucsc.edu/2026/01/misleading-text-can-hijack-ai-enabled-robots/), [The Register](https://www.theregister.com/2026/01/30/road_sign_hijack_ai/). A survey notes that any channel feeding data to the LLM is a potential vector — [arXiv 2601.02377](https://arxiv.org/pdf/2601.02377). Injection is also possible through printed notices or appliance labels in multi-agent robot settings — [arXiv 2608.00747](https://arxiv.org/pdf/2608.00747).
- **OWASP Top 10 for LLM Applications 2025.**
  - The list: LLM01 Prompt Injection, LLM02 Sensitive Information Disclosure, LLM03 Supply Chain, LLM04 Data and Model Poisoning, LLM05 Improper Output Handling, LLM06 Excessive Agency, LLM07 System Prompt Leakage, LLM08 Vector and Embedding Weaknesses, LLM09 Misinformation, LLM10 Unbounded Consumption — [OWASP](https://genai.owasp.org/llm-top-10/).
  - LLM06 mitigations: minimise extensions and their functionality; downstream permissions; human approval for high-impact actions; "authorization belongs in downstream systems, not in the LLM's decision"; logging; rate limiting — [OWASP LLM06](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/).
- **OWASP Top 10 for Agentic Applications (published 9 Dec 2025, labelled "2026").** ASI01 Agent Goal Hijack, ASI02 Tool Misuse and Exploitation, ASI03 Identity and Privilege Abuse, ASI04 Agentic Supply Chain Vulnerabilities, ASI05 Unexpected Code Execution, ASI06 Memory and Context Poisoning, ASI07 Insecure Inter-Agent Communication, ASI08 Cascading Failures, ASI09 Human Agent Trust Exploitation, ASI10 Rogue Agents — [OWASP resource page](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications/), [Promptfoo list](https://www.promptfoo.dev/docs/red-team/owasp-agentic-ai/).

### Inferences
- **Mapping to the challenge.** The AI agent issuing commands is the threat surface described by ASI01, ASI02, ASI08 and ASI10. The safety layer is the LLM06/ASI02 mitigation ("authorization outside the model"). If the team adds its own LLM, that LLM becomes a new ASI01/LLM01 surface, especially if free-text fields from the agent (e.g., a "reason" string) or event messages are put into its prompt.
- **Staleness.** Even the best-case 1.3–2 s first-token latency (plus network from Munich and output time) means any LLM judgement describes the plant 2–10 ticks in the past. Because the simulation evolves independently of the agent loop, LLM advice must be timestamped and expire (TTL).
- **Unreproducibility.** Sampling parameters are locked on current Claude models, so identical inputs can give different outputs. Decisions that depend on the LLM cannot be reproduced exactly, which is a further reason to keep it off the decision path and to log full prompts, responses, model ID and latency.
- **Confidence.** DeepMind relied on model-based uncertainty estimates. An LLM's self-reported "confidence" is not an equivalent calibrated quantity (I found no source in this session establishing calibration), so it should not gate actions.

### Gaps
- I found no published p95/p99 tail-latency or outage statistics for the current Anthropic and OpenAI endpoints. Artificial Analysis publishes rolling averages, not distributions.
- I did not verify OpenAI's sampling-parameter support on the GPT-6 family.
- Network latency from a Munich venue to the API endpoints is unmeasured; the team should measure it on site.

## 4. Current model options and runtime properties (Nov 2026)

### Takeaway
For anything near the loop, use the cheapest, fastest tier with reasoning switched off:
- `claude-haiku-5-5` with `thinking: {"type": "disabled"}` (allowed at effort ≤ high);
- `gpt-6-luna` with reasoning effort `none`.

Both cost $0.10/MTok input and $0.50/MTok output, about 0.03 cents per short call. Even these need roughly 1.3 s or more to the first answer token. Flagships (Opus 5.5, Fable 5.2, GPT-6.2 Astra) are for offline work: rule authoring, report writing, coding.

### Cited Findings

**Anthropic Claude 5 family** — [models overview](https://platform.claude.com/docs/en/about-claude/models/overview), [pricing](https://platform.claude.com/docs/en/about-claude/pricing)

| Model (API ID) | Price in/out | Cache hit | Comparative latency | Thinking | Notes |
|---|---|---|---|---|---|
| Claude Fable 5.2 (`claude-fable-5-2`) | $8 / $40 | $0.20 | Moderate | Adaptive, always on; `disabled` rejected | Default effort `high`; "demanding reasoning and long-horizon agentic work"; fast mode $16/$80 |
| Claude Opus 5.5 (`claude-opus-5-5`) | $4 / $20 | $0.20 | Moderate | Always on; `disabled` rejected | Default effort `medium`; Anthropic's suggested starting model; fast mode $8/$40 (up to 2.5× output speed) |
| Claude Sonnet 5.5 (`claude-sonnet-5-5`) | $2 / $10 | $0.10 | Fast | Adaptive; `disabled` → 400 error; lowest setting is `between_tools` (effort ≤ high) | Default effort `high` |
| Claude Haiku 5.5 (`claude-haiku-5-5`) | $0.10 / $0.50 (prompts ≤100k tokens); $0.50 / $2.50 above | $0.01 | Fastest | Adaptive; `disabled` allowed at effort ≤ high | Default effort `medium`; "for high-volume, latency-sensitive tasks such as classification, extraction, and routing"; released 7 Oct 2026 per [Artificial Analysis](https://artificialanalysis.ai/models/claude-haiku-5-5) |

- Model properties: all four have 1M-token context, 128K max output and a reliable knowledge cutoff of June 2026. Batch API is 50% off — [Anthropic](https://platform.claude.com/docs/en/about-claude/models/overview). Thinking configuration per model is in the [thinking docs](https://platform.claude.com/docs/en/build-with-claude/thinking).
- Older models still listed, e.g., Claude Haiku 4.5 at $1/$5 and Sonnet 4.6 at $3/$15 — [Anthropic](https://platform.claude.com/docs/en/about-claude/models/overview).
- Tokenizer: Claude 4.7+ models use a tokenizer that produces about 30% more tokens for the same text — [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing).
- Tool use adds a system prompt of 286 tokens on Haiku/Sonnet/Opus 5.5 (406 for Haiku 5.5 with forced `tool_choice`) — [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing).
- Prompt caching (Anthropic): 5-minute write = 1.25× input price, 1-hour write = 2×, read = 0.1× on most models (0.05× on Opus/Sonnet 5.5, 0.025× on Fable 5.2). Automatic caching is enabled with a single top-level `cache_control` field — [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing). Cached reads do not count toward input-tokens-per-minute limits — [rate limits](https://platform.claude.com/docs/en/api/rate-limits).
- Rate limits (Anthropic) — [rate limits](https://platform.claude.com/docs/en/api/rate-limits):
  - Start tier, Haiku/Sonnet/Opus 5.5: 4,000 RPM, 2,000,000 input tokens/min, 400,000 output tokens/min.
  - Build tier: 10,000 RPM, 5M input, 1M output.
  - Monthly spend caps: Start $500, Build $1,000, Scale $200,000.
  - Token-bucket algorithm; ramp limits apply.
- Structured outputs (Anthropic) — [structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs):
  - `output_config.format` with `type: "json_schema"`, plus `strict: true` on tool definitions; marked stable.
  - Guaranteed "through constrained decoding" ("No JSON parsing errors").
  - Python helper `client.messages.parse(..., output_format=PydanticModel)` → `response.parsed_output`.
  - No numeric or string-length constraints; objects need `additionalProperties: false`.

**OpenAI current lineup** — [models](https://developers.openai.com/api/docs/models), [pricing](https://developers.openai.com/api/docs/pricing)

| Model (ID) | Positioning | Price in / cached / out | Reasoning effort options |
|---|---|---|---|
| GPT-6.2 Astra (`gpt-6.2-astra`) | Flagship for complex reasoning and coding | $8 / $0.40 / $40 | low … max |
| GPT-6.2 Sol (`gpt-6.2-sol`) | "Our go-to model for everyday work" | $2 / $0.10 / $10 | low … max |
| GPT-6.1 Terra (`gpt-6.1-terra`) | "A fast, efficient model …" | $1 / $0.05 / $5 | none, low … max |
| GPT-6 Luna (`gpt-6-luna`) | "Our most efficient model for focused, high-volume tasks" | $0.10 / $0.01 / $0.50 | none, low … max |

- All four have a 1.05M context and 128K max output; knowledge cutoffs are 18 May 2026 (Astra, Luna) and 1 Jun 2026 (Sol, Terra) — [OpenAI models](https://developers.openai.com/api/docs/models).
- Prices are for ≤272K input tokens. Older or cheaper models remain, e.g., `gpt-5-nano` $0.05/$0.005/$0.40, `gpt-5.4-nano` $0.20/$0.02/$1.25, `gpt-5.4-mini` $0.75/$0.075/$4.50 — [OpenAI pricing](https://developers.openai.com/api/docs/pricing).
- Processing tiers — [OpenAI pricing](https://developers.openai.com/api/docs/pricing):
  - "Priority processing was renamed Fast mode on July 30, 2026" (e.g., gpt-6.2-sol Fast $4/$0.20/$20).
  - "Ultrafast" exists on select models (e.g., gpt-6.1-sol $12/$0.60/$60).
  - Flex is being wound down.
  - Batch is discounted (gpt-6.2-sol $1/$0.05/$5).
- GPT-6 Luna released 22 Sep 2026 — [Artificial Analysis](https://artificialanalysis.ai/models/gpt-6-luna).
- Structured outputs (OpenAI) — [OpenAI docs](https://developers.openai.com/api/docs/guides/structured-outputs):
  - Responses API `text: {format: {type: "json_schema", strict: true, schema: …}}`, or strict function calling.
  - Python `client.responses.parse(text_format=PydanticModel)` → `output_parsed`.
  - Refusals may not follow the schema.
  - "We recommend always using Structured Outputs instead of JSON mode".

**Measured speed** (Artificial Analysis, rolling 5-day averages, runs every 6 h; their own benchmark prompts, not 200-token JSON)
- GPT-6 Luna: output 102 tok/s (none) to 129 tok/s (max); first answer token 1.33 s (none), 2.04 s (low) — [Artificial Analysis](https://artificialanalysis.ai/models/gpt-6-luna).
- Claude Haiku 5.5: output 218 tok/s (low) to 245 tok/s (max); first answer token 7.15 s (low), 9.98 s (medium). Peer-median first answer token is 9.66 s. No thinking-disabled variant was measured — [Artificial Analysis](https://artificialanalysis.ai/models/claude-haiku-5-5).

**Local fallback via Ollama**
- Ollama's `format` parameter takes a JSON schema (Pydantic `model_json_schema()` is recommended). It also works through the OpenAI-compatible `response_format`. "Ollama's Cloud currently does not support structured outputs" — [Ollama docs](https://docs.ollama.com/capabilities/structured-outputs).
- A third-party guide warns that models can still leak conversational preamble, so validate the output — [makandracards](https://makandracards.com/makandra/626409-ollama-structured-input-output).

### Inferences
- **Back-of-envelope per call** (my calculation): ~2,000 input tokens, ~200 output tokens, no caching, no thinking tokens.

| Model | Cost per call | Cost per hour at 1 call/s (3,600 calls) | Est. latency (first token + 200 tokens at measured speed) |
|---|---|---|---|
| claude-haiku-5-5 | $0.0003 | ≈ $1.08 | Low effort ≈ 7.15 + 0.92 ≈ 8.1 s; thinking disabled: **unmeasured, test it** |
| gpt-6-luna | $0.0003 | ≈ $1.08 | `none` ≈ 1.33 + 1.96 ≈ 3.3 s; ≈ 1.6 s with a ~30-token verdict |
| gpt-5-nano | $0.00018 | ≈ $0.65 | Not measured here |
| gpt-6.1-terra | $0.003 | ≈ $10.8 | Not measured here |
| claude-sonnet-5-5 / gpt-6.2-sol | $0.006 | ≈ $21.6 | Not measured at low effort here |
| claude-opus-5-5 | $0.012 | ≈ $43 | Thinking always on |
| claude-fable-5-2 / gpt-6.2-astra | $0.024 | ≈ $86 | Thinking always on / reasoning |

  Thinking tokens are billed as output and can multiply these figures. Claude's tokenizer adds about 30% tokens.
- **Cost is not the constraint; latency and availability are.** 1 Hz equals 60 RPM, which is far below the 4,000 RPM Start tier. However, an Evaluation-tier organisation or a ramp limit could still throw 429s, so test with the actual hackathon credits early.
- **Keep LLM outputs tiny.** Output time dominates once there is no reasoning (200 tokens ≈ 0.9–2 s). Use enum verdicts and rule IDs, not prose, for anything time-sensitive, and generate prose only in the offline explainer.
- **Warm-up.** Send one warm-up request per schema at startup to absorb grammar-compilation latency.

### Gaps
- I found no independent latency measurement for `claude-haiku-5-5` with thinking disabled, or for short-prompt, 200-token JSON answers from any model. Artificial Analysis's prompt length for these pages is not stated.
- I did not retrieve OpenAI per-tier rate limits for the GPT-6 family.
- I did not retrieve the minimum cacheable prompt lengths for either provider.
- I found no measured Ollama latency on typical student laptops; it depends on hardware and model size.

## 5. Real deployments of AI operating physical infrastructure

### Takeaway
The reference deployment is Google/DeepMind's data-centre cooling AI. It went from advisory (2016) to direct control (2018) only behind eight safety mechanisms: two-layer verification, uncertainty filtering, automatic failover to a neutral state, rules-based backup and human override. It acted every 5 minutes, not every second. Industrial vendors (Siemens) and recent HVAC research keep LLMs in an assistant role, with a conventional controller enforcing limits.

### Cited Findings
- **DeepMind 2016 (20 Jul 2016):** a machine-learning recommendation system reduced cooling energy "by up to 40%", using neural networks on historical sensor data to predict temperatures over the next hour. A ~15% PUE-related improvement is reported (wording varies across sources) — [DeepMind 2016](https://deepmind.google/blog/deepmind-ai-reduces-google-data-centre-cooling-bill-by-40/), [Google blog](https://blog.google/company-news/outreach-and-initiatives/environment/deepmind-ai-reduces-energy-used-for/).
- **DeepMind/Google 2018 (17 Aug 2018):** direct autonomous control — [DeepMind blog](https://deepmind.google/blog/safety-first-ai-for-autonomous-data-centre-cooling-and-industrial-control/).
  - "Every five minutes" the cloud AI takes a snapshot from thousands of sensors.
  - Its actions are checked against operator-defined constraints, then re-verified by the local control system.
  - The eight mechanisms: (1) continuous monitoring for constraint violations, (2) automatic failover to a neutral state, (3) smooth transfer during failover, (4) two-layer verification, (5) constant communication between cloud and plant, (6) uncertainty estimation that discards low-confidence actions, (7) rules and heuristics as backup, (8) human override that supersedes AI actions.
  - Operators "can choose to exit AI control mode at any time".
  - Savings: ~30% on average, rising from ~12% at launch over nine months.
  - Why direct control: implementing the 2016 recommendations required too much operator effort — [Google blog 2018](https://blog.google/inside-google/infrastructure/safety-first-ai-autonomous-data-center-cooling-and-industrial-control/).
  - DeepMind deliberately constrained the optimisation boundaries to a narrower operating regime, trading some savings for safety — [The Register](https://www.theregister.com/2018/08/17/google_data_centers_deepmind_ai/), [MIT Technology Review](https://www.technologyreview.com/2018/08/17/140987/google-just-gave-control-over-data-center-cooling-to-an-ai).
- **Siemens industrial AI agents (press release May 2025):**
  - "Users retain complete control, selecting which tasks they wish to delegate to AI agents".
  - The Operations Copilot is planned to interact with agents such as "Safe Velocity", which analyses safety laser-scanner data and monitors AGV speed.
  - Some wording describes agents executing processes "without human intervention".
  - Sources: [Siemens press](https://press.siemens.com/global/en/pressrelease/siemens-introduces-ai-agents-industrial-automation), [Siemens news](https://news.siemens.com/en-us/ai-agents-manufacturing), [Business Wire](https://www.businesswire.com/news/home/20250512053219/en).
  - A Siemens page mentions an "Eigen Engineering Agent" unveiled at Hannover Messe (2026), moving "from assistance to autonomous execution" — [Siemens](https://www.siemens.com/global/en/company/stories/digital-enterprise/ai-in-engineering.html).
- **Building automation / HVAC research:**
  - A critical review of LLMs for HVAC operations sets a minimum package: source grounding, "human review before execution of safety-adjacent outputs", a "hard-coded fallback controller", audit logging. Its verdict for closed-loop control is "LLM advisory only; physics layer decides" — [arXiv 2609.05314](https://arxiv.org/pdf/2609.05314).
  - Other designs: an LLM generating action masks for RL — [arXiv 2603.26050](https://arxiv.org/html/2603.26050v1); LLM agents generating PI controller code that is then tuned by PSO and tested on BOPTest (AutoControl) — [project page](https://huziqi.github.io/portfolio/autocontrol/); an LLM as a meta-policy over RL controllers, noting that low-level rule-based/MPC/RL controllers "ensure safety" — [KIT](https://publikationen.bibliothek.kit.edu/1000193931/184744843); occupant-feedback agentic HVAC control (Cambridge, 2025) — [Office-in-the-Loop](https://resolve.cambridge.org/core/services/aop-cambridge-core/content/view/B6CE619AC4EBC5EB1E917F55835B4692/S2632673625100105a.pdf/office-in-the-loop-an-investigation-into-agentic-ai-for-advanced-building-hvac-control-systems.pdf).

### Inferences
- The DeepMind design maps almost one-to-one onto the challenge rubric:
  - two-layer verification → the safety layer;
  - failover to a neutral state → a fail-closed default that still keeps hazard-reducing actuation available;
  - uncertainty filtering → sensor quality flags (stale/missing);
  - human override → an operator endpoint;
  - continuous monitoring → structured logs.

  Quoting the "eight mechanisms" and the 5-minute cadence (300× slower than the 1 Hz sim) is a strong, credible slide.
- None of the cited industrial or HVAC deployments puts an LLM directly in a sub-second safety interlock. That is evidence that the conservative design is also the industry-aligned one.

### Gaps
- Siemens' concrete safeguards for its agents (approval gates, interlocks, audit design) were not found in public material.
- DeepMind's control system was not an LLM. It is prior art for "ML in the loop", not for LLMs specifically.
- I found no public incident reports about LLM agents operating building or data-centre actuators.

## 6. Open-source Python repos for guardrail proxies or tool-call firewalls

### Takeaway
None of these needs to be adopted for the core. A FastAPI + Pydantic gate with hand-written rules is simpler and more transparent for beginners. The repos are useful as citations and pattern sources. If a library is used at all, it should be for the LLM-facing side (validating LLM outputs), never as the authority on actuators.

### Cited Findings
- **NeMo Guardrails (NVIDIA):** mature, versioned docs (v0.2x); YAML/Colang rails; IORails low-latency engine; a server mode exists — [NVIDIA docs](https://docs.nvidia.com/nemo/guardrails/reference/engine-feature-support), [server API](https://docs.nvidia.com/nemo/guardrails/guardrails-python-sdk/nemoguardrails/server).
- **Guardrails AI:** `guardrails-ai` on PyPI (0.9.1 seen); `guardrails-api` FastAPI server with OpenAI-compatible endpoints; validators migrating to `guardrails-ai-<name>` PyPI packages (cutoff 25 Aug 2026) — [PyPI](https://pypi.org/project/guardrails-ai), [HUB_UPDATE](https://raw.githubusercontent.com/guardrails-ai/guardrails/main/HUB_UPDATE.md).
- **LlamaFirewall (Meta):** `pip install llamafirewall`; PromptGuard 2, AlignmentCheck, CodeShield — [PyPI](https://pypi.org/project/llamafirewall/), [arXiv](https://arxiv.org/abs/2505.03574).
- **Invariant Guardrails/Gateway:** Apache-2.0; `invariant-ai` package; MCP/LLM proxy — [PyPI](https://pypi.org/project/invariant-ai/), [blog](https://invariantlabs.ai/blog/guardrails).
- **Vendor agent SDKs with interception points:** OpenAI Agents SDK (tool input/output guardrails) — [docs](https://openai.github.io/openai-agents-python/guardrails/); Claude Agent SDK for Python (`claude_agent_sdk`, `ClaudeAgentOptions`, PreToolUse hooks, `can_use_tool`) — [docs](https://code.claude.com/docs/en/agent-sdk/permissions).
- **Research code:** AgentSpec (LangChain integration) — [GitHub](https://github.com/haoyuwang99/AgentSpec); CaMeL — [GitHub](https://github.com/google-research/camel-prompt-injection); NL2LTL (`pip install nl2ltl`, MIT) — [GitHub](https://www.github.com/IBM/nl2ltl); nl2spec — [arXiv](https://arxiv.org/abs/2303.04864).
- **MCP gateways (early stage; maturity unverified):** OpenGate — [GitHub](https://github.com/ymstar/opengate); arbitus (MIT) — [GitHub](https://github.com/nfvelten/arbitus); mcp-zero (deny by default) — [GitHub](https://github.com/abwaters/mcp-zero); Intercept (YAML policies) — [ecosyste.ms](https://awesome.ecosyste.ms/projects/github.com%2FPolicyLayer%2FIntercept); SentinelGate (CEL) — [mcpservers.org](https://mcpservers.org/servers/sentinel-gate/sentinelgate); GitHub's gh-aw-mcpg — [GitHub](https://github.com/github/gh-aw-mcpg).
- **Pydantic is the common denominator:** both vendor SDKs parse structured outputs directly into Pydantic models (`messages.parse`, `responses.parse`) — [Anthropic](https://platform.claude.com/docs/en/build-with-claude/structured-outputs), [OpenAI](https://developers.openai.com/api/docs/guides/structured-outputs). Ollama also recommends Pydantic schemas — [Ollama](https://docs.ollama.com/capabilities/structured-outputs).

### Inferences
- **Recommended stack (my judgement):** FastAPI endpoint → Pydantic command model → pure-Python rule functions (AgentSpec-style trigger/predicate/enforcement, each with a stable rule ID) → JSON-lines log. LLM calls are made only with the vendor SDK's `parse` helpers and a hard `timeout`.
- **Adding NeMo or Guardrails AI** would add dependency weight and learning time with little benefit for 0/1 actuator commands. Mention them in the "related work" slide instead.

### Gaps
- I did not compare GitHub stars, release cadence or maintenance status, so maturity labels other than "early/alpha (self-described)" are not established.

## Implications for the hackathon team

**Recommendations (concrete)**
1. **Keep the LLM off the decision path.** Deterministic code alone decides permit or block within the 1 s tick (sub-ms to a few ms of overhead is typical for rule checks; Simplex decision modules add about 0.03 ms on average, [arXiv 2610.35040](https://arxiv.org/pdf/2610.35040)). This is the core message for judges: "an LLM must not become a new single point of failure."
2. **Spend about 20–25% of the AI-focused member's hours on one or two "AI around the loop" features.** In order of value per hour:
   - (i) An LLM incident-report / "why was this blocked?" explainer over the JSON decision log.
   - (ii) An LLM red-team generator that writes adversarial command sequences (locally valid, globally unsafe) as pytest cases.
   - (iii) Optionally, an asynchronous "ratchet" supervisor that can only set closed-set, TTL-limited caution flags on hazard-creating actions.
3. **Model choices.**
   - Near-loop advisor: `claude-haiku-5-5` with `thinking: {"type":"disabled"}` at effort ≤ high, or `gpt-6-luna` with reasoning `none`. Both $0.10/$0.50 per MTok.
   - Explainer/reports: `claude-sonnet-5-5` (use `thinking: {"type":"between_tools"}` for speed) or `gpt-6.2-sol`.
   - Rule drafting, coding and test generation: the coding assistants (Opus 5.5 / Fable 5.2 / GPT-6.2 Astra class).
   - Sources: [Anthropic thinking docs](https://platform.claude.com/docs/en/build-with-claude/thinking), [OpenAI models](https://developers.openai.com/api/docs/models).
4. **Make every LLM output structured and re-validated.** Use `messages.parse` / `responses.parse` with Pydantic, then validate ranges and allowed values in your own code, because Claude schemas cannot express min/max ([Anthropic](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)). Send a warm-up request per schema at startup.
5. **Timeouts, circuit breaker and fail-neutral advice.** Use a hard client timeout (e.g., ≤ 2–3 s for the advisor). After N failures, disable the advisor and log it. Advisory flags expire. The deterministic core stays fail-closed on its own errors, as the challenge requires.
6. **Injection hygiene.**
   - Never put the agent's free-text fields into a prompt for an LLM that can influence decisions.
   - Pass sensor data as typed numbers with quality flags.
   - Treat everything the agent sends as untrusted data (CaMeL principle, [arXiv 2503.18813](https://arxiv.org/abs/2503.18813)).
   - The LLM may only add restrictions from an enum; it can never remove them.
7. **Observability.** Log one JSON line per decision: timestamp, tick, command, rule IDs evaluated and fired, inputs with quality flags, advisory flags in effect (with LLM call ID, model ID, latency), decision and decision latency. Because the LLM is nondeterministic (locked sampling parameters), also log the LLM's prompt hash and response ([Anthropic thinking docs](https://platform.claude.com/docs/en/build-with-claude/thinking)).
8. **Credits and limits.** At 1 call/s, a small model costs about $1 per hour (my calculation). Set a spend limit in the console, check the organisation's tier on day 1 (Evaluation-tier organisations have lower limits; ramp limits can 429 bursts — [Anthropic rate limits](https://platform.claude.com/docs/en/api/rate-limits)), and keep a local Ollama model as an offline fallback for the *explainer only* ([Ollama](https://docs.ollama.com/capabilities/structured-outputs)).

**Pitfalls**
- **Outdated code from AI assistants:**
  - `temperature=0` (or any temperature/top_p/top_k) returns 400 on current Claude models, and on every model from API version 2026-10-21.
  - `thinking: {"type": "enabled", "budget_tokens": …}` returns 400 on Haiku/Sonnet/Opus 5.5.
  - Sonnet 5.5 rejects `thinking: disabled`.
  - Opus 5.5 and Fable 5.2 cannot turn thinking off.
  - Source: [Anthropic thinking docs](https://platform.claude.com/docs/en/build-with-claude/thinking). Pin model IDs exactly as listed.
- **Default effort is slow:** Haiku 5.5 defaults to `medium` effort, about 10 s to the first answer token on Artificial Analysis's benchmark. Max effort can take minutes ([Artificial Analysis](https://artificialanalysis.ai/models/claude-haiku-5-5)).
- **Thinking off has side effects:** Haiku 5.5 with thinking off may skip a needed tool call when JSON output is requested, so prefer JSON output without tools for the advisor ([Anthropic](https://platform.claude.com/docs/en/build-with-claude/thinking)).
- **"More blocking = safer" is false here.** Blocking door unlocks, alarms, evacuation lights or exhaust can endanger people and reduce availability. Restrict the ratchet to preconditions on hazard-creating actuators.
- **Parallel guardrails let side effects through:** an OpenAI Agents SDK input guardrail in parallel mode may let tools run before the tripwire fires ([OpenAI docs](https://openai.github.io/openai-agents-python/guardrails/)). Any check on the agent side is a bonus; the server-side gate is the authority.
- **Content-safety classifiers are the wrong tool:** using Llama Guard or similar for physical safety solves the wrong problem ([Artificial Analysis guardrail benchmark](https://artificialanalysis.ai/articles/guardrail-safety-benchmark)).
- **Explanations can be over-trusted:** LLM explanations can be confidently wrong (LLM09, ASI09). Always show the deterministic rule ID next to the LLM narrative.

**Presentation hooks**
- "DeepMind's cooling AI acted once every 5 minutes and still needed eight safety mechanisms, including two-layer verification and human override. Our plant ticks at 1 Hz — 300× faster." ([DeepMind 2018](https://deepmind.google/blog/safety-first-ai-for-autonomous-data-centre-cooling-and-industrial-control/))
- "The fastest small LLM we measured on public benchmarks needs 1.3 s before its first answer token. That is longer than one simulation tick. At maximum reasoning effort, flagship models need 2–6 minutes." ([Artificial Analysis](https://artificialanalysis.ai/leaderboards/models))
- "Simplex architecture / AI control: treat the agent as an untrusted controller; our layer is the trusted monitor; the LLM is an advisor that can only make the system more careful." ([arXiv 2102.12981](https://arxiv.org/abs/2102.12981), [arXiv 2312.06942](https://arxiv.org/abs/2312.06942))
- "OWASP LLM06 says authorization belongs outside the model. We built exactly that, and mapped our tests to OWASP ASI02 Tool Misuse and ASI08 Cascading Failures." ([OWASP LLM06](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/), [OWASP agentic](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications/))
- "AgentSpec-style rules (trigger → predicate → enforcement), drafted with LLM help but human-reviewed, because LLM-drafted rules caught only ~71% of hazards in the literature." ([arXiv 2503.18666](https://arxiv.org/abs/2503.18666))
- "Industry consensus for HVAC: 'LLM advisory only; physics layer decides'." ([arXiv 2609.05314](https://arxiv.org/pdf/2609.05314))
- Demo idea: a dashboard panel that shows the "LLM second opinion (shadow mode)" next to deterministic decisions, with agreement rate. It shows ambition while showing the LLM never had authority.
