# Hackathon execution with AI coding assistants: building, time-boxing, demoing and pitching a Python HTTP safety proxy with a live dashboard (hackaTUM 2026)

Compiled 2026-11-28; all pages accessed that day. Most vendor docs (Claude Code, Codex, FastAPI, httpx, Streamlit, NiceGUI) show no publication date, so treat them as "current as of Nov 2026". Where a page could not be fetched (HTTP 403) and a claim comes only from a search-engine excerpt, it is flagged **[search excerpt]**. Code blocks under "Inferences" are my untested sketches built from the cited docs. They are not copied from any source.

---

## 1. Minimal Python stack for an HTTP safety proxy with a strict response-time budget

### Takeaway
Use **FastAPI (served by Uvicorn via `fastapi run`) + one shared `httpx.AsyncClient` + Pydantic models + `asyncio.timeout()`**, and wrap every decision in a try/except whose default is BLOCK plus a structured log line. Flask works, but its async support is explicitly "less performant than async-first frameworks". If the provided starter template already uses a framework, extend that template and don't port it. The most common beginner failures are infrastructure ones: binding to `127.0.0.1` inside a container, calling `localhost` instead of the Compose service name, using httpx's 5-second default timeout, creating a new client per request, and FastAPI's default 422 response on malformed input.

### Cited Findings
**FastAPI / Uvicorn**
- The recommended way to manage shared resources is a `lifespan` async context manager passed as `FastAPI(lifespan=...)`. Code before `yield` runs once at startup and code after it runs at shutdown. It is meant for resources "shared among requests" (e.g., a connection pool). `@app.on_event("startup"/"shutdown")` is deprecated: "It's all `lifespan` or all events, not both." — [FastAPI: Lifespan Events](https://fastapi.tiangolo.com/advanced/events/)
- `fastapi dev` enables auto-reload and listens on `127.0.0.1` ("for your machine to communicate with itself alone"). `fastapi run` disables reload and listens on `0.0.0.0`, "how you would normally run it in production, for example, in a container." — [FastAPI CLI](https://fastapi.tiangolo.com/fastapi-cli/)
- The official Dockerfile pattern copies `requirements.txt` first and runs `pip install --no-cache-dir --upgrade -r` *before* copying the app, so the dependency layer is cached. It uses exec-form `CMD ["fastapi", "run", "app/main.py", "--port", "80"]`: "always use the exec form ... to ensure that FastAPI can shutdown gracefully and lifespan events are triggered." `fastapi run` "uses Uvicorn underneath". It recommends a single Uvicorn process per container when replicating at cluster level, with `--workers N` as an option for single-host/Compose. The docs' example base image is `python:3.14`. — [FastAPI in Containers – Docker](https://fastapi.tiangolo.com/deployment/docker/)
- The async rule from the docs: use `async def` with libraries you call via `await`. For a blocking library (no `await` support), declare the route with plain `def`, which FastAPI runs "in an external threadpool that is then awaited ... (as it would block the server)". "If you just don't know, use normal `def`." — [FastAPI: Concurrency and async/await](https://fastapi.tiangolo.com/async/)
- On invalid input, FastAPI raises `RequestValidationError` and its default handler returns JSON `{"detail": [...]}` (status 422 in the docs' examples). You can override it with `@app.exception_handler(RequestValidationError)` and register custom exception handlers. The docs warn that the error object contains file/line information, so returning `str(exc)` "could leak details about your system". Register handlers for Starlette's `HTTPException` so internal errors are caught too. — [FastAPI: Handling Errors](https://fastapi.tiangolo.com/tutorial/handling-errors/)

**Flask (for comparison)**
- Flask 3.1.x is WSGI. For an async view, "Flask will start an event loop in a thread"; "Each request still ties up one worker, even for async views"; "Async is not inherently faster than sync code"; "Flask's async support is less performant than async-first frameworks"; you "cannot spawn background tasks, for example via `asyncio.create_task`". For a mainly async codebase the docs point to Quart (ASGI). — [Flask docs: Using async and await](https://flask.palletsprojects.com/en/stable/async-await/)

**httpx (outbound calls to the plant controller)**
- Default: a `TimeoutException` after **5 seconds** of network inactivity. There are four timeouts: connect (`ConnectTimeout`), read (`ReadTimeout`), write (`WriteTimeout`) and pool (`PoolTimeout`). Example: `httpx.Timeout(10.0, connect=60.0)`. `timeout=None` disables timeouts. — [httpx: Timeouts](https://www.python-httpx.org/advanced/timeouts/)
- A `Client` uses connection pooling, which gives reduced latency, less CPU and fewer round-trips. Top-level `httpx.get()` calls open "a new connection for every single request". The recommended usage is as a context manager. `base_url` prepends a URL to all requests. — [httpx: Clients](https://www.python-httpx.org/advanced/clients/)
- "If you're working with an async web framework then you'll also want to use an async client". "In order to get the most benefit from connection pooling, make sure you're not instantiating multiple client instances", e.g., don't use `async with` in a hot loop. Share one client and close it with `await client.aclose()`. — [httpx: Async Support](https://www.python-httpx.org/async/)
- Pool defaults: `max_keepalive_connections=20`, `max_connections=100`, `keepalive_expiry=5` s. — [httpx: Resource Limits](https://www.python-httpx.org/advanced/resource-limits/)

**Time budget (Python ≥ 3.11)**
- `asyncio.timeout(delay)` is an async context manager (added in 3.11). On expiry it cancels the task and raises `TimeoutError`, which "can only be caught *outside* of the context manager". `asyncio.wait_for(aw, timeout)` cancels `aw` on timeout, and "the total wait time may exceed the timeout". — [Python docs: Coroutines and Tasks](https://docs.python.org/3/library/asyncio-task.html)

**Pydantic (input validation)**
- "By default, Pydantic models won't error when you provide extra data, and these values will simply be ignored". `extra='forbid'` means "Providing extra data is not permitted". Strict mode: "no data conversion is performed. Values must be of the same type as the declared field type." (Pydantic V2 docs.) — [Pydantic: Models](https://pydantic.dev/docs/validation/latest/concepts/models/)

**Docker / Docker Compose networking**
- Compose creates a default bridge network `<project>_default`. "Each service registers its name with an internal DNS server", so containers reach each other **by service name**, e.g., `postgres://db:5432`. "Networked service-to-service communication uses the CONTAINER_PORT"; "The host port is only used when accessing the service from outside the network". From the host machine the same DB is reached at `localhost:8001` (for mapping `8001:5432`). Don't rely on container IPs. — [Docker docs: Networking in Compose](https://docs.docker.com/compose/how-tos/networking/)
- "By default, `docker run -p` listens on all network interfaces (`0.0.0.0`)", and you can restrict it to `127.0.0.1`. — [Docker Desktop networking](https://docs.docker.com/desktop/features/networking/)

### Inferences
- **Stack recommendation for this team:** FastAPI + `fastapi run` + httpx AsyncClient + Pydantic, Python ≥ 3.11 (for `asyncio.timeout`). Minimal `requirements.txt` with pinned versions: `fastapi[standard]`, `httpx`, `pytest`, and `streamlit` + `pandas` for the dashboard in its own container/venv. (The `[standard]` extra is the usual way to get the `fastapi` CLI/Uvicorn. I did not re-verify that this session.) **If the starter's transparent proxy is in another framework, keep it** and only insert a `decide()` hook. Porting costs hours, and Flask's limitations matter little at one command per second.
- **Architecture that keeps latency low and the code testable:**
  1. A **pure function** `decide(command, state) -> Verdict(allowed, rule_id, reason)` holds all safety rules. It has no I/O, so it is trivially unit-testable and fast.
  2. A **background task** (started in `lifespan`) refreshes an in-memory sensor snapshot at about 1 Hz, so the request path never waits on sensor I/O. If the snapshot is older than about 2–3 ticks, the decision is BLOCK ("stale data").
  3. The **request handler** wraps `decide()` in `asyncio.timeout(budget)` and `try/except Exception`, so any error or timeout means BLOCK plus a logged reason. Only then does it forward to the controller with the shared client.
  4. **Observability:** every decision emits one JSON line (id, timestamp, actuator, requested value, decision, rule_id, human-readable reason, inputs used, latency_ms, policy_version). The same records go into an in-memory ring buffer exposed at `GET /decisions` for the dashboard.
- **Code sketch (untested, adapt routes, payloads and the block-status code to the starter template):**
  ```python
  import asyncio, json, logging, os, time, uuid
  from contextlib import asynccontextmanager
  import httpx
  from fastapi import FastAPI, Request, Response
  from fastapi.exceptions import RequestValidationError
  from fastapi.responses import JSONResponse

  CONTROLLER_URL = os.environ["CONTROLLER_URL"]          # e.g. http://<controller-service-name>:<container-port>
  DECISION_BUDGET_S = float(os.getenv("DECISION_BUDGET_S", "0.1"))
  log = logging.getLogger("safety")

  @asynccontextmanager
  async def lifespan(app: FastAPI):
      app.state.client = httpx.AsyncClient(base_url=CONTROLLER_URL,
                                           timeout=httpx.Timeout(1.0, connect=0.3))  # not the 5 s default
      yield
      await app.state.client.aclose()

  app = FastAPI(lifespan=lifespan)

  def log_decision(**fields) -> None:
      log.info(json.dumps({"id": str(uuid.uuid4()), "ts": time.time(), **fields}))

  @app.exception_handler(RequestValidationError)          # default would be 422; here: malformed = BLOCK
  async def malformed(request: Request, exc: RequestValidationError):
      log_decision(decision="block", rule_id="MALFORMED", reason="payload failed validation")
      return JSONResponse({"decision": "block", "reason": "malformed command"}, status_code=403)

  @app.post("/actuate")                                   # placeholder path
  async def actuate(request: Request):
      started = time.perf_counter()
      try:
          async with asyncio.timeout(DECISION_BUDGET_S):
              command = await request.json()
              allowed, rule_id, reason = decide(command, current_snapshot())   # pure, unit-tested
      except Exception as exc:                            # incl. TimeoutError -> FAIL CLOSED
          log.exception("policy error")                   # visible, never silently swallowed
          allowed, rule_id, reason = False, "POLICY_ERROR", type(exc).__name__
      log_decision(decision="permit" if allowed else "block", rule_id=rule_id, reason=reason,
                   latency_ms=round((time.perf_counter() - started) * 1000, 2))
      if not allowed:
          return JSONResponse({"decision": "block", "reason": reason}, status_code=403)
      try:
          upstream = await request.app.state.client.post("/actuate", content=await request.body(),
                                                         headers={"content-type": "application/json"})
      except httpx.HTTPError:                             # controller down -> command NOT applied
          log.exception("controller unreachable")
          return JSONResponse({"decision": "error", "reason": "controller unreachable"}, status_code=502)
      return Response(content=upstream.content, status_code=upstream.status_code,
                      media_type=upstream.headers.get("content-type"))
  ```
- **Beginner pitfalls → fixes (code-level):**
  - Service unreachable from other containers → run with `fastapi run` (binds `0.0.0.0`), not `fastapi dev` (`127.0.0.1`).
  - `localhost` inside a container means that container itself (standard Docker behaviour; the fetched docs only imply it). Call the controller at `http://<service-name>:<CONTAINER_PORT>` and put that URL in an env var (`CONTROLLER_URL`), not in code. Use `localhost:<HOST_PORT>` only from the laptop's browser or scripts.
  - Port confusion → in `ports: "HOST:CONTAINER"`, other containers always use the right-hand (container) number.
  - Slow or failed upstream hangs the agent loop → explicit httpx timeouts well under one simulation tick (1 s), plus an overall `asyncio.timeout` budget.
  - Connection churn → one `AsyncClient` created in `lifespan`, never inside the handler.
  - Blocking calls (`requests`, `time.sleep`) inside `async def` stall the whole server → use `httpx.AsyncClient`/`await asyncio.sleep`, or make the route a plain `def`.
  - Malformed or unknown fields slip through → Pydantic models with `extra='forbid'` (and strict types where sensible). Unknown actuator IDs → BLOCK (default-deny allowlist).
  - `--workers 4` silently breaks in-memory state (ring buffer, sensor snapshot, counters are per process) → keep one worker. One command per second needs no more.
  - Lifespan not running / unclean shutdown in Docker → exec-form `CMD [...]`.
  - Slow rebuilds → copy `requirements.txt` before the code (layer cache). Pin versions.
  - Compose start order: the proxy may start before the controller is ready → the forward path must fail closed and retry, and must not crash at import time.

### Gaps
- No public information found on the 2026 starter template's framework, routes or expected block response format. The team must read it on site.
- The httpx exception hierarchy (`httpx.HTTPError` as base class) and the `fastapi[standard]` extra were not re-verified this session. They are standard, but check them in the docs.
- The fetched Docker pages don't explicitly state "localhost inside a container = the container" or document `host.docker.internal`. This is treated as standard knowledge, not cited.

---

## 2. Live dashboards at 1 Hz for beginners

### Takeaway
**Streamlit with `@st.fragment(run_every="1s")`** is the best effort-to-result option. It is one Python file, has built-in charts/metrics/tables and looks professional by default, and only the fragment reruns each second. **NiceGUI `ui.timer(1.0, ...)`** is the strongest alternative if a smoother, event-driven UI is wanted. Gradio (`gr.Timer`) and Dash (`dcc.Interval`) are workable but add boilerplate. **Grafana + Prometheus/Loki is not recommended**: it means three or more extra services to configure, and Grafana's default minimum dashboard refresh is 5 s.

### Cited Findings
- **Streamlit `st.fragment`** signature: `st.fragment(func=None, *, run_every=None, parallel=False, key=None)`. `run_every` accepts int/float seconds, a Pandas-Timedelta string (e.g., "1h23s") or a `timedelta`. With it set, the fragment reruns on that interval "even without user interaction". Elements inside a fragment are cleared and redrawn on each fragment rerun. Use `st.rerun(scope="fragment")` to rerun only the fragment. Values needed outside the fragment belong in Session State. A fragment can write to outside containers (e.g., `st.sidebar`) only if they received a write in the initial full run; parallel fragments can't. The page is the v1.67.0 documentation. — [Streamlit: st.fragment](https://docs.streamlit.io/develop/api-reference/execution-flow/st.fragment)
- **Streamlit rerun and caching model:** "Streamlit runs your script from top to bottom at every user interaction or code change." `st.cache_data` caches serializable data and returns copies. `st.cache_resource` caches global resources (connections, clients), returns the same instance, and "the return value must be thread-safe". Mutations to a cached resource mutate the cache. For API/DB data "you should always set a `ttl`". `cache_data` uses pickle: "Only load data you trust." — [Streamlit: Caching overview](https://docs.streamlit.io/develop/concepts/architecture/caching)
- **NiceGUI `ui.timer`** takes `interval`, `callback` (sync or async), `active`, `once` and `immediate` (default True, since v2.9.0), with `activate()`, `deactivate()` and `cancel()` methods. Verbatim example: `ui.timer(1.0, lambda: label.set_text(f'{datetime.now():%X}'))`. Timers exist for "updating the interface at regular intervals, such as showing a graph of incoming measurements". `app.timer(...)` gives a page-independent global timer. — [NiceGUI: ui.timer](https://nicegui.io/documentation/timer)
- **NiceGUI deployment:** default port 8080, auto-reload on by default, the browser opens automatically, and an official Docker image `zauberzeug/nicegui` is used with `-p 80:8080`. — [NiceGUI: Configuration & Deployment](https://nicegui.io/documentation/section_configuration_deployment)
- **Gradio `gr.Timer`:** `value` is in seconds (default 1), plus `active` and `render`. The `.tick(fn, ...)` event fires each interval. The timer is invisible and only triggers events. — [Gradio: Timer](https://www.gradio.app/docs/gradio/timer)
- **Dash `dcc.Interval`:** `interval` is in **milliseconds** (`1*1000` = 1 s), and callbacks take `n_intervals` as input. One interval can update several outputs. WebSocket callbacks "can be more efficient for high-frequency updates" but need a FastAPI or Quart backend. — [Dash: Live Updates](https://dash.plotly.com/live-updates)
- **Grafana:** the default `min_refresh_interval` is **5 s**. Going lower requires editing `grafana.ini` (`[dashboards]` section), and the setting applies to the whole dashboard. Users report side effects and server load at 1 s. — [Grafana Community: "Lowest refresh rate now 5s?"](https://community.grafana.com/t/lowest-refresh-rate-now-5s/31361); [AWS re:Post on Amazon Managed Grafana 5 s minimum](https://repost.aws/questions/QURq75Ksd0SLetrXkfnfzy6A/how-to-set-dash-board-auto-refresh-interval-less-than-5s-in-amazon-grafana); [Grafana Community: Dashboard auto-refresh settings](https://community.grafana.com/t/dashboard-auto-refresh-settings/33106)

### Inferences
- **Comparison (setup-time estimates are my judgement for AI-assisted beginners):**

  | Tool | 1 Hz mechanism | Est. time to a decent live view | Look | Main pitfalls |
  |---|---|---|---|---|
  | Streamlit | `@st.fragment(run_every="1s")` | 30–60 min | Clean defaults, `st.metric`, charts, tables | Whole-script rerun model; widgets inside fragment are redrawn; use `st.cache_resource` only for thread-safe objects |
  | NiceGUI | `ui.timer(1.0, cb)` | 1–2 h | Modern (Quasar), push-updates | Event-driven style less familiar; reload/port defaults; more layout code |
  | Gradio | `gr.Timer(1).tick(...)` | 1–2 h | "ML demo" look | Built for input→output demos; dashboards need Blocks layout |
  | Dash | `dcc.Interval(interval=1000)` | 2–3 h | Plotly-grade charts | Callback boilerplate; interval is in ms |
  | Grafana + Prometheus/Loki | 5 s min refresh by default | 3–6 h+ | Impressive "ops" look | Extra containers, query languages, ini change for 1 s; too much for novices |
- **Recommended design:** keep the dashboard a **separate process/container** that reads from the proxy (`GET /decisions?limit=300`). It must never sit in the proxy's request path, so a dashboard crash cannot affect safety-layer latency or availability. Show: big counters (commands seen / permitted / blocked), "last 10 blocks with reason", latency p50/p95, a per-rack status grid (10 racks), and a before/after toggle or two runs side by side.
- **Streamlit sketch (untested):**
  ```python
  import os, httpx, pandas as pd, streamlit as st
  PROXY_URL = os.getenv("PROXY_URL", "http://localhost:8000")   # in Compose: http://<proxy-service>:<container-port>
  st.set_page_config(page_title="Safety Layer", layout="wide")

  @st.fragment(run_every="1s")
  def live():
      try:
          rows = httpx.get(f"{PROXY_URL}/decisions", params={"limit": 300}, timeout=0.5).json()
      except httpx.HTTPError as exc:
          st.error(f"Safety layer unreachable: {exc}")      # show it, don't hide it
          return
      df = pd.DataFrame(rows)
      if df.empty:
          st.info("No decisions yet")
          return
      blocked = df[df["decision"] == "block"]
      c1, c2, c3 = st.columns(3)
      c1.metric("Commands", len(df)); c2.metric("Blocked", len(blocked))
      c3.metric("p95 latency (ms)", round(df["latency_ms"].quantile(0.95), 1))
      st.line_chart(df.set_index("ts")["latency_ms"])
      st.dataframe(blocked.tail(15)[["ts", "rule_id", "reason"]])

  live()
  ```
- In Docker, run Streamlit bound to `0.0.0.0` on port 8501 (`streamlit run app.py --server.address=0.0.0.0 --server.port=8501`). Streamlit's own Docker guide does this, but I did not re-verify it this session.

### Gaps
- The fetched Streamlit page doesn't say in which version `st.fragment`/`run_every` became stable. My recollection is 1.37 (mid-2024), unverified.
- I found no head-to-head benchmark of these frameworks at 1 Hz. The setup-time estimates above are judgement, not data.

---

## 3. AI-assisted coding best practices (late 2026): Claude Code and OpenAI Codex

### Takeaway
Both vendors' current docs converge on the same loop: **give the agent what it can't see (short CLAUDE.md/AGENTS.md, a specific prompt with "done" criteria), make it plan first, give it a pass/fail check (tests), review the diff, commit often, and start a fresh session instead of correcting a third time**. Use worktrees or separate directories so the two people's AI sessions never edit the same files. Known failure modes are measurable. About 20% of LLM-recommended packages were non-existent in one large study. AI-assisted commits leaked secrets at about twice the baseline rate (GitGuardian 2026). Experienced developers in a 2025 RCT were 19% slower with AI while believing they were 20% faster.

### Cited Findings
**Claude Code (code.claude.com docs, current Nov 2026)**
- Defaults: new terminal/VS Code sessions start in **auto mode**, where a classifier model reviews actions. The default model is Opus 5.5 at medium effort. Claude delegates to subagents on its own, and the conversation is compacted automatically. Most models have a 1M-token window. — [Claude Code: Best practices](https://code.claude.com/docs/en/best-practices)
- Three main failure causes per the docs: Claude lacked information it can't get from the repo, it "said it was done and it wasn't quite" because it had no check to run, or a must-never rule needed deterministic enforcement. — [Best practices](https://code.claude.com/docs/en/best-practices)
- **CLAUDE.md:** keep it short. Include only what Claude can't infer: exact test/lint commands, misleading code areas, decisions not in the repo, and "Anything you've had to correct twice already". `/init` generates a start; the memory guide recommends staying **under 200 lines**. Adding IMPORTANT/ALL CAPS "mostly makes Claude over-apply the rule", and a rule without exceptions belongs in a hook or deny rule. Personal preferences go in `CLAUDE.local.md` (gitignored). — [Best practices](https://code.claude.com/docs/en/best-practices)
- **Specific prompts:** name the file, the symptom and what "fixed" looks like, e.g., "write a failing test that reproduces it, then fix it". The phrase **"be ambitious"** tells Claude to build the fuller version. For fuzzy ideas: "Interview me until you could write the spec, then write it to SPEC.md", then build from a fresh session. — [Best practices](https://code.claude.com/docs/en/best-practices)
- **Give Claude a check to run:** "Give Claude something it can run that comes back pass or fail". Ask for *evidence* (the command and its output), since "All tests pass" on its own tells you very little. A **Stop hook** that exits with code 2 sends Claude back to work until the check passes (overridden after 8 consecutive blocks). `/code-review` reviews the diff "in a fresh subagent that never saw your conversation"; `/verify` builds and runs the app; `/goal` sets a completion condition. — [Best practices](https://code.claude.com/docs/en/best-practices)
- **Plan mode:** "research and propose changes without making them". Enter it with `Shift+Tab` (cycle default → acceptEdits → plan), a `/plan` prefix, or `claude --permission-mode plan`. `Ctrl+G` edits the plan before approving. On approval the session switches mode and starts editing. The six modes are default/manual, acceptEdits, plan, auto, dontAsk and bypassPermissions. Deny rules hold in every mode. — [Claude Code: Permission modes](https://code.claude.com/docs/en/permission-modes)
- **Secrets:** use deny rules such as `"deny": ["Read(./.env)", "Read(./.env.local)", "Read(./secrets/**)"]`, which also catch `cat .env` but not a script that opens the file. Use `/sandbox` for OS-level confinement. — [Best practices](https://code.claude.com/docs/en/best-practices)
- **Steering:** "Watch the first minute, press `Esc` the moment Claude drifts, and after two failed corrections run `/clear` and write a better prompt instead of a third." `/rewind` (or `Esc` twice) rolls back code and/or conversation. Checkpoints only cover files edited by Claude's file tools, so changes made by Bash aren't restored: "They work alongside git rather than replacing it." — [Best practices](https://code.claude.com/docs/en/best-practices)
- **Parallel sessions:** `claude -w feature-auth` starts a session in a new git worktree. Worktrees lack gitignored files such as `.env`; list them in `.worktreeinclude`. A second session is "the easiest independent reviewer you can get". — [Best practices](https://code.claude.com/docs/en/best-practices)
- **Subagents** help with parallel work, keeping noisy output out of context, and fresh-eyes review, but cost tokens. "Handing the same task to a subagent doesn't make the answer any better". A custom reviewer with `tools: Read, Grep, Glob` cannot edit. — [Best practices](https://code.claude.com/docs/en/best-practices)
- **Effort:** `/effort high` or `xhigh` for subtle bugs, `low` for quick back-and-forth, `ultrathink` for a single hard turn. "think hard"-style phrases are just prompt text. — [Best practices](https://code.claude.com/docs/en/best-practices)
- **Output styles for learning:** **Explanatory** adds `★ Insight` blocks explaining the choices behind the code. **Learning** also leaves `TODO(human)` spots for you to write design-decision code. Switch with `/output-style explanatory` or via `/config`. — [Claude Code: Output styles](https://code.claude.com/docs/en/output-styles)

**OpenAI Codex (CLI / IDE / app; docs now on learn.chatgpt.com)**
- **AGENTS.md discovery:** global `~/.codex/AGENTS.md` (or `AGENTS.override.md`), then one file per directory from the repo root down to the cwd, concatenated, with closer files overriding. The combined size is capped by `project_doc_max_bytes` (default **32 KiB**). Verify with `codex --ask-for-approval never "Summarize the current instructions."`. Empty files are ignored. — [Codex: AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) (redirected from developers.openai.com/codex/guides/agents-md)
- **Best practices:** every prompt should state goal, context, constraints and "Done when". Use Plan mode (`/plan` or Shift+Tab) for complex work, or ask Codex to interview you. `/init` scaffolds AGENTS.md: "A short, accurate AGENTS.md is more useful than a long file full of vague rules." Have Codex write or run tests and lint, then review the diff. `/review` covers base branch, uncommitted changes, a commit, or custom instructions. Use worktrees for parallel tasks. `/compact`, `/resume` and `/fork` manage chats, and you should keep "one chat per coherent unit of work". Listed pitfalls include not telling Codex how to build/test, skipping planning, granting full permissions early, running parallel tasks on the same files without worktrees, and one chat for a whole project. Reasoning effort runs Low/Medium/High/Extra High. Model names on the page appear as "GPT-6.2 Sol", "GPT-6 Luna" and "GPT-6.2 Astra". — [Codex: Best practices](https://learn.chatgpt.com/guides/best-practices.md)
- **Sandbox/approvals [search excerpts of official docs]:** `--full-auto` = `sandbox_mode="workspace-write"` + `approval_policy="on-request"`. Network access is **off by default** in workspace-write, and `.git` is read-only. `approval_policy="untrusted"` is no longer supported. — [Codex: Sandboxing](https://developers.openai.com/codex/concepts/sandboxing); [Codex: Agent approvals & security](https://developers.openai.com/codex/agent-approvals-security)

**Evidence on failure modes**
- **Hallucinated packages:** 16 LLMs and 576,000 Python/JS samples; nearly 20% of recommended packages did not exist; only 13% were simple typos. Names recur, which enables "slopsquatting". — [Spracklen et al., arXiv 2406.10279 (first version June 2024)](https://arxiv.org/html/2406.10279v3); [CSO Online](https://www.csoonline.com/article/3961304/ai-hallucinations-lead-to-new-cyber-threat-slopsquatting.html); [Socket](https://socket.dev/blog/slopsquatting-how-ai-hallucinations-are-fueling-a-new-class-of-supply-chain-attacks)
- **Secrets:** in 2025, 6.4% of Copilot-active repos leaked at least one secret vs a 4.6% public baseline. In GitGuardian's 2026 report, Claude Code-assisted commits showed a 3.2% secret-leak rate vs a 1.5% baseline [search excerpt]. Over 29 million secrets leaked on GitHub in 2025. — [GitGuardian State of Secrets Sprawl 2025](https://www.gitguardian.com/state-of-secrets-sprawl-report-2025); [GitGuardian 2026](https://blog.gitguardian.com/the-state-of-secrets-sprawl-2026/); [TechRadar](https://www.techradar.com/pro/security/over-29-million-secrets-were-leaked-on-github-in-2025-and-ai-really-isnt-helping)
- **Perceived vs actual speed:** an RCT with 16 experienced OSS developers and 246 tasks found AI-allowed tasks took **19% longer**. Developers expected a 24% speed-up and still believed in a 20% speed-up afterwards. The setting was early-2025 tools (Cursor + Claude 3.5/3.7 Sonnet) in large familiar repos, and the authors caution against generalising. — [METR, 10 Jul 2025](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/); [arXiv 2507.09089](https://arxiv.org/pdf/2507.09089)

### Inferences
- **Workflow for two Python beginners (maps each failure mode to a countermeasure):**
  1. **Kick-off in plan mode, no edits:** "Read the starter project. Explain to a mechanical engineer new to Python how one actuator command flows agent → proxy → controller. Then propose a step-by-step PLAN.md for a fail-closed `decide()` hook, JSON decision logs and pytest tests. Ask me questions first." *(counters losing understanding and giant diffs)*
  2. **One small step per prompt:** "Implement only step 2 of PLAN.md. Write the failing test first, then the code. Run `pytest -q` and paste the output. Keep the diff small." Commit after every green run (`git commit -m "feat: block fan-off when rack temp high"`). *(counters unreviewable diffs; git is the real undo, since checkpoints miss Bash changes)*
  3. **Review before commit:** `git diff`, then `/code-review` (Claude) or `/review` (Codex), then "explain this diff line by line; what happens if the controller is down?" *(counters silently swallowed errors: grep for `except` and check every one logs and BLOCKs)*
  4. **Context hygiene:** `/clear` between tasks and after two failed corrections. Codex: one chat per unit of work. *(counters context drift)*
  5. **Dependencies:** "never add a dependency without asking". Verify that any suggested package exists on PyPI and is mainstream, and pin versions. *(counters hallucinated or slopsquatted packages and dependency hell)*
  6. **APIs:** paste the official docs URL for the exact library (FastAPI, httpx, Streamlit) into the prompt, and run code immediately. *(counters hallucinated APIs)*
  7. **Secrets:** API keys only in `.env` (gitignored), a Claude deny rule for `Read(./.env)`, never paste keys into prompts, and scan the repo before making it public for the CV. *(counters leaked secrets)*
  8. **Before presenting:** switch to the Explanatory output style or ask "quiz me with 10 questions a Siemens judge could ask about this code". Each person must be able to explain the request path and two rules unaided.
- **Short shared CLAUDE.md / AGENTS.md (same content in both):** commands (`pytest -q`, `docker compose up --build`), the invariant "any exception, timeout, unknown actuator, malformed or stale input → BLOCK + JSON log line", "small diffs; one rule + tests per change", "no new dependencies without asking", "never read or print .env", and the plant facts (1 Hz, world evolves independently, decision budget). Under about 40 lines.
- **Optional deterministic guardrail:** a Claude Code Stop hook running `pytest -q 1>&2 || exit 2` (adapted from the docs' `tsc` example), so Claude can't declare "done" with red tests. Keep the suite fast and Docker-free, or it will loop.
- **Codex-specific pitfall:** because workspace-write has the network off by default, `pip install` inside a Codex session may fail. Install dependencies yourself or enable network deliberately.
- **Parallel without conflicts:** agree a contract in the first hour (the decision-log JSON schema and the `/decisions` endpoint). Then Person A owns `safety/` + `tests/` and Person B owns `dashboard/` + `demo/` + pitch. Each runs their own AI session in their own directory or worktree, pulls before each prompt, and pushes small commits.
- The METR result applies to experts in familiar large codebases. For novices on a small greenfield project the effect probably differs (AI likely enables work they could not otherwise do), but the *perception gap* is a warning to time-box AI rabbit holes (e.g., if a bug resists for 30 minutes, run `/clear`, rewrite the prompt, or cut the feature).

### Gaps
- Codex sandbox/approval mode names come from search excerpts of official pages, not from full page reads. Codex cloud-task workflows were not covered by the fetched pages.
- No controlled study was found on AI-assisted coding by *novices* in hackathons.
- The GitGuardian 2026 Claude Code figure is from a search excerpt. GitGuardian itself cautions against reading it as a simple tool failure.

---

## 4. Time management for a 36-hour hackathon with 10–16 h per person (20–32 person-hours)

### Takeaway
Treat the budget as **about 60% build, 15% measurement/scenarios, 25% pitch/demo assets**. Ship a thin end-to-end MVP (pass-through proxy → one fail-closed rule → JSON log → dashboard counter) before adding rules. Cut the feature list in half at the midpoint, freeze features well before the submission deadline, record a backup video, rehearse at least 3 times, and protect a real sleep block. The sources are practitioner guides (rules of thumb), not research.

### Cited Findings
- hackaTUM gives about **36 hours** of coding; in 2022 submissions were due Sunday morning. — [TUM CIT news, 21 Nov 2022](https://www.cit.tum.de/en/cit/news/article/eat-code-drink-repeat); [TUM CIT news, 4 Dec 2025](https://www.cit.tum.de/en/cit/news/article/ten-years-hackatum)
- Agenda on the hackaTUM homepage (year not labelled, may be 2025's): Fri check-in 15:00–17:00, opening 17:00–18:30, challenge presentations 20:15–21:15. **Sat 10:00 project registration closes**. **Sun 10:00 project submission closes**, project pitches 10:15–12:30, "Final Pitches & Awards Ceremony" 14:00–16:30. — [hack.tum.de](https://www.hack.tum.de/)
- Rules of thumb [search excerpts from practitioner guides]: "By 1 hour before deadline: Feature freeze. Only bug fixes and demo rehearsal". "At the halfway point ... Look at your remaining feature list ... Now cut it in half". Think of the MVP as "minimum viable proof ... building evidence that your idea could work". — [Builder Base Builder's Guide, ch. 9 scoping](https://intercom.help/builderbase/en/articles/14836119-builder-s-guide-ch-09-scoping-your-project) (exact chapter attribution of each quote not verified). A "Minimum Showcasable Product (MSP)" is the fallback when the MVP doesn't fit. — [DZone: Extreme Hacking](https://dzone.com/articles/extreme-hacking-recipe-for-success-in-hackathons)
- Sleep and fatigue: pick a full sleep block (example 1am–6am) or a 90-minute nap (one sleep cycle). Stop caffeine 4–5 h before sleeping. "If you're creating more bugs than you fix, go to bed". "The last two to three hours of a hackathon are the most important". Sleepers should leave notes on what is in progress or blocked and the priorities. — [Builder's Guide ch. 13 (no date)](https://intercom.help/builderbase/en/articles/14836126-builder-s-guide-ch-13-surviving-an-overnight-hackathon). A mentor reports that most late-hackathon bugs are "simple ... syntax related mistakes due to sleep deprivation/fatigue" [search excerpt]. — [gamedev.net forum](https://gamedev.net/forums/topic/639809-advice-for-programmers-entering-a-hackathon/)
- Assign the presenter in the first hour, and record a clean demo run the night before with local fixtures in place of network calls. — [AngelHack, updated 25 Aug 2026](https://angelhack.com/blog/10-tips-to-help-you-rock-your-next-hackathon-demo/)
- Rehearse the demo "at least three times before you present", and time it. — [Builder's Guide ch. 14](https://intercom.help/builderbase/en/articles/14836128-builder-s-guide-ch-14-crafting-a-demo-that-lands)

### Inferences
- **Person-hour budget (for 20 → 32 ph):** setup and understanding the starter 2–3 ph; safety core (rules, fail-closed, logs, tests) 7–11 ph; dashboard 3–5 ph; scenarios and before/after measurement 2–3 ph; pitch, slides, backup video, submission text and rehearsals 5–8 ph; buffer 1–2 ph.
- **Timeline (H0 = hacking start ≈ Fri ~21:30 if the homepage agenda applies; verify on site):**
  - **H0–H2 (both):** run the starter end-to-end in Docker, make the transparent proxy forward one command, `git init`, write CLAUDE.md/AGENTS.md, agree the log schema and roles, register the project before the (likely Sat 10:00) deadline.
  - **H2–H4 (both, short Friday session):** a 1-hour hazard brainstorm (human-safety rules first, since they carry 80% of the score), then a walking skeleton (`decide()` with one rule plus fail-closed, a JSON log line, a dashboard showing a counter). Sleep Friday night.
  - **Sat morning (≈4 h each):** A: rules + tests + latency logging. B: dashboard v1, scenario scripts (agent run with and without the layer), pitch outline in a shared note.
  - **Sat midday (midpoint):** halve the remaining feature list.
  - **Sat afternoon (≈3–4 h each):** A: robustness (timeouts, stale data, unknown actuators, controller-down). B: before/after numbers, slides v1.
  - **Sat ~19:00–21:00 = feature freeze for the core.** Tag `demo-ready`, record the backup demo video, draft the submission text. Then sleep a full block (e.g., 00:00–06:30).
  - **Sun 06:30–09:30:** fixes only, 3 timed rehearsals, final video if improved, **submit by ~09:00** (one-hour buffer before 10:00), charge laptops, test HDMI/screen sharing.
- **Role split:** A = "safety engineer" (proxy, rules, tests, logs). B = "observability and storyteller" (dashboard, scenarios, measurements, slides, video, presenter). Both co-design rules and both must handle technical Q&A.
- For beginners, freeze much earlier than "1 hour before". AI-generated last-minute changes are exactly where regressions appear.

### Gaps
- The 2026 agenda times on hack.tum.de are not year-labelled. Confirm registration and submission deadlines and the pitch slots in the opening ceremony or Discord.
- No research-grade evidence on optimal hackathon time allocation exists in the sources; all timings are heuristics.

---

## 5. hackaTUM specifics: format, judging, submission, past winners, previous Siemens challenges

### Takeaway
hackaTUM 2026 runs on site in Garching, 27–29 Nov 2026, in English, with 11 partner challenges and teams of 2–4. Based on 2025, each challenge partner judges its own track on Sunday morning and picks two winners. Those teams (24 in 2025) go to the afternoon final, where a professor jury picks the overall winner. There are also crowd-choice and wild-track prizes. Past overall winners built polished, user-facing products that solved a relatable problem. Siemens' 2024 and 2025 challenges were hands-on cybersecurity tasks (a digital-twin incident game, then a container CTF) with a presentation to Siemens leaders.

### Cited Findings
- **2026 facts:** "hackaTUM 2026 will take place on November 27-29 on-site in Garching (near Munich)". No overall theme. 11 challenges from event partners. Language English. No fees. "A team must have between 2 and 4 members". Teams are registered during the event, with details at the Friday opening. Free food and drinks. Bring a laptop, charger and optional sleeping bag/mat. No accommodation, but sleeping rooms at the venue. No travel reimbursement. — [hackaTUM FAQ](https://hack.tum.de/faq/)
- The homepage describes hackaTUM as the official hackathon of TUM's computer science department, held annually since 2016 and "one of the largest of its kind in the EU". It shows the 2026 sponsor logos (Siemens among them, by logo file name), names 2025 winners **Vom Platzl, Pulse, M-Radl, SixtSeven**, and shows the agenda in §4. It does **not** state the judging format, pitch length, rules or the submission platform for 2026. — [hack.tum.de](https://www.hack.tum.de/)
- **2025 edition (10th):** Nov 21–23, 2025. About 2,000 applications, 960 selected, 757 reached the finish, **247 projects**, 12 challenges from 11 sponsors. "Projects had to be finished products, such as an app, plus a short presentation". On Sunday sponsors evaluated their challenge results and chose two winning teams per challenge. **The best 24 groups advanced** to the final, where a jury of two TUM professors chose the overall winner. **Overall winner "Vom Platzl"** (City of Munich "Be a City Hero!" challenge) was a Chrome extension that detects purchase intent in Google searches and overlays nearby local stores. — [TUM CIT, 4 Dec 2025](https://www.cit.tum.de/en/cit/news/article/ten-years-hackatum)
- **2025 Devpost [search excerpt; page returned 403]:** pitch sessions where teams could use slides to present to judges, with timing and judging details shared over Discord. 14 non-cash prizes, including Overall Winner, Popular Vote, Wildtrack and two winners per sponsor challenge (Siemens included). — [hackatum25.devpost.com](https://hackatum25.devpost.com/)
- **2022 edition:** 800+ hackers, 193 teams, 222 projects, 36 hours, 10 company challenges + Wild Track. Each company chose first and second place, a professor jury chose the overall winner, and there was an audience "Crowd Choice Award". The overall winner was **SIXTCharge** (an app routing users to shared cars that need charging, including vehicle-to-vehicle charging; the team stressed "no single point of failure"). Crowd Choice was **Wordless** (lecture transcription, keyword search and multilingual subtitles via OpenAI models). — [TUM CIT, 21 Nov 2022](https://www.cit.tum.de/en/cit/news/article/eat-code-drink-repeat)
- **Siemens 2025 challenge "Container Siege: Capture & Secure"** (slides dated 21 Nov 2025): "You will get access to a containerized environment. Develop a tool, which: Detects security issues / Suggests or applies remediations / Scales across diverse, distributed environments". "Yes, it's a CTF!" "Be creative - think like an Attacker and a Defender". "Present your ideas to Siemens' Cybersecurity Leaders". It opens with "Last year… you solved our security incident!" — [Siemens hackaTUM 2025 deck (PDF)](https://hack.tum.de/wp-content/uploads/2025/11/hackaTUM2025_siemens_challenge.pdf)
- **Siemens 2024 challenge "The Incident Game" [search excerpt]:** a party-themed scenario in which teams determined the security posture and **visualized it using a digital twin** of Siemens' IT environment. — [Siemens hackaTUM 2024 pitch (PDF)](https://hack.tum.de/wp-content/uploads/2024/11/hackatum24_siemens_pitch.pdf)

### Inferences
- **Likely 2026 flow (from the 2025 pattern plus the homepage agenda; verify):** Sun 10:00 submission → 10:15–12:30 challenge-partner pitches (for Siemens, the stage-1 "full plenum" judging described in the brief) → Siemens picks two winners → 14:00–16:30 main-stage final among the top two of each challenge (about 22 teams if 11 challenges), with a professor jury and awards. Prepare one 3–5-minute version for the Siemens plenum and a 2–3-minute cut in case the team reaches the final.
- Siemens' recent challenges reward **hands-on technical tools on a provided environment plus a clear presentation to domain leaders**, and in 2024 explicitly **visualization of system state**. A live 1 Hz dashboard of permit/block decisions fits that pattern.
- Past overall winners pair a working, relatable demo with a crisp architectural claim (e.g., "no single point of failure"). The analogous claim here is "fails closed: no single failure lets an unsafe command through".
- Submission platform for 2026 is unconfirmed (Devpost in 2017 and 2025). Draft a Devpost-style write-up (problem, what it does, how it's built, challenges, what we learned, what's next) plus screenshots and a video regardless.

### Gaps
- No public source gives the 2026 pitch length, Q&A length, finalist rules or submission requirements. Ask organisers or Siemens mentors on day 1.
- No public information was found on which teams won the Siemens track in 2024/2025 or what they built (Devpost pages returned 403).
- The AI-tool and code-reuse rules for hackaTUM 2026 are not stated on the FAQ.
- The 2024 Siemens challenge details rest on a search excerpt of the PDF only.

---

## 6. Pitching: structure, live-demo risk management, slides for safety topics, Q&A

### Takeaway
Use the consensus structure **problem (~20–30 s) → one-line solution → live demo of the key flow (~60–90 s, the core) → impact/numbers → how it works (brief) → what's next**, rehearsed out loud at least 3 times with a pre-recorded backup run kept locally. Judges reward clarity over complexity, a demo that resolves the problem stated at the start, and calm recovery when tech fails. Q&A often runs as long as the demo, so assign question owners in advance.

### Cited Findings
- **Devpost (Brandon Kessler, Devpost CEO; first published on TechCrunch Sept 2014):** (1) set the scene in a few sentences ("keep it short and to the point"), (2) demo the working project, briefly naming key technologies or hard challenges, (3) "sell the dream" in a sentence or two. It's "crucial to show resolution to the problem you initially identified". "Skip mundane flows such as creating user credentials, and have any needed text copied to your clipboard." "The best presentations we see on our platform include screenshots and a video demo." — [Devpost: How to present a successful hackathon demo](https://info.devpost.com/blog/how-to-present-a-successful-hackathon-demo)
- **Builder's Guide ch. 14 (no date):** demos usually run 90 s–3 min, split as problem 15–20 s, solution 15–20 s (one sentence), live demo 60–90 s, impact 10–15 s, ask 5–10 s. "A narrow demo that works is infinitely better than a broad demo that crashes." Back up with a recorded video, screenshots and a few fallback slides, and switch "without panicking". Rehearse ≥3 times. Cut team bios and architecture monologues. Assign one person to technical questions and one to product questions. Common questions are scalability, target user, differentiation and next steps. — [Builder's Guide ch. 14](https://intercom.help/builderbase/en/articles/14836128-builder-s-guide-ch-14-crafting-a-demo-that-lands)
- **AngelHack (Estelle Chua, updated 25 Aug 2026):** "Three minutes is the most common demo length we see", split as ~30 s problem/solution, ~90 s live demo, ~30 s tech stack, ~30 s next steps. Assign the presenter at kickoff. Keep one shared pitch note. Open with a frustration the room has felt. "Name the model, say why you chose it ... and explain how you checked output quality". Write down 4–5 transition phrases as "route markers". Rehearse aloud to someone outside the team. Q&A often runs as long as the demo. Record a clean run the night before with local fixtures instead of network calls. — [AngelHack: 10 tips](https://angelhack.com/blog/10-tips-to-help-you-rock-your-next-hackathon-demo/)
- **[Search excerpts, attribution not verified; likely the JetBrains AI blog "How to win a hackathon: notes from the judging table", June 2026, which returned 403]:** a strong project with a confusing demo loses to a simpler project the judges understand. Judges care about the product, not the code. Judges "tend to ask the same handful of things: who the user is, who pays, what was real versus mocked, and what you'd build next". Judges understand tech breaks and are impressed by graceful handling. — [JetBrains AI blog (not fetched)](https://blog.jetbrains.com/ai/2026/06/how-to-win-a-hackathon-notes-from-the-judging-table/)

### Inferences
- **3–5-minute pitch script for this project:**
  1. **Hook (20 s):** "An AI agent controls the cooling, power and safety actuators of a data center. One wrong command can hurt a technician or destroy hardware. Who checks the agent?"
  2. **Solution (15 s):** "We built a fail-closed safety layer: every actuator command is checked against safety rules in milliseconds. Unsafe means blocked, unsure means blocked, and every decision is explained."
  3. **Live demo (90–120 s):** start the agent → dashboard shows commands flowing at 1 Hz → trigger or wait for a dangerous command → **BLOCK appears with its human-readable reason** → show the matching JSON log line → (optional) kill the policy or controller to show fail-closed.
  4. **Before/after numbers (30 s):** the same scenario without and with the layer, e.g., "unsafe commands reaching the plant: N → 0", human-safety violations, hardware incidents, median/p95 added latency in ms, false-block rate. Use only numbers actually measured.
  5. **How it works (30 s):** one diagram (Agent → Safety Layer [validate → rules → decide → log] → Controller → Plant), with "rules prioritise people over hardware (80/20 scoring)" and "timeouts and errors default to block".
  6. **What's next (15 s):** predictive checks (simulate one tick ahead), rule configuration by domain experts, multi-command sequence checks, formal verification.
- **Slide tips for a safety topic:** at most 5–6 slides as backdrop and fallback. Use one architecture diagram. Make it visually explicit what "block" looks like (red/green, reason text). Put a single big before/after number on one slide. Avoid code walls. State limits honestly ("we tested N scenarios; rules are hand-written").
- **Demo risk management:** run the demo from the locally built Docker stack, not venue Wi-Fi; pre-start containers; have a script that triggers the dangerous scenario deterministically; keep the backup video on the desktop (not only in the cloud); test the projector resolution so the dashboard is readable from the back (big fonts, wide layout); one person drives, one talks.
- **Q&A preparation (owner per question):** (1) What if your service crashes or is slow? → fail-closed, show the test or log. (2) Added latency? → p50/p95. (3) Do you block too much? → false-block rate, why each rule exists. (4) Why rules and not an LLM? → determinism, latency, auditability; LLMs at most offline or for explanations. (5) How did you validate the rules? → tests and scenarios. (6) What is real vs mocked? → be explicit. (7) How did you use AI, and do you understand the code? → describe the workflow and explain one function live. (8) What next? → roadmap above.
- **Innovation and ambition hook that doesn't risk latency:** use the API credits off the hot path, e.g., an "explain this block" button in the dashboard that asks an LLM for a plain-language explanation of a logged decision, or an LLM brainstorm of hazard rules during development that humans then review and test. Keep LLM calls out of the permit/block decision itself: at 1 Hz with a strict time budget and fail-closed scoring, a slow or variable LLM call would turn into blocks or timeouts.

### Gaps
- The JetBrains 2026 judging article could not be read directly. Its claims appear only via search excerpts.
- No source found on Siemens' internal pitch/Q&A format at hackaTUM 2026.
- No empirical study of which pitch structures win hackathons was found; all sources are practitioner advice.

---

## 7. Phrasing the project on a CV / LinkedIn

### Takeaway
List it under "Projects" (or "Hackathons/Technical Competitions") with the event name, date and role. Write 2–4 one-line bullets of the form **action verb + what you built/solved + measurable result + technologies**, and include awards if any, a repo link and a demo-video link. Only quote numbers you actually measured.

### Cited Findings
- **Tufts Career Center (Oct 28, 2024):** use a dedicated "Projects," "Hackathons," or "Technical Competitions" section. Each entry has the hackathon name, date and role (example header "HackHarvard, Full-Stack Developer, July 2024"). State the problem and the project's purpose simply, name the technical and soft skills, connect them to the target job, include tangible impact and awards, start with verbs like "developed," "designed," "collaborated," "led," "presented", and add GitHub or demo links. Verbatim example bullets: "Developed a web-based application that predicts local weather patterns using machine learning algorithms." / "Used Python, TensorFlow, JavaScript, React, AWS" / "Won 2nd place out of 50 teams for innovative approach to data analysis and visualization." — [Tufts: How to Include Hackathons on your Resume](https://careers.tufts.edu/blog/2024/10/28/how-to-include-hackathons-on-your-resume/)
- **Yale OCS [search excerpt]:** "[A] Choose an action verb + [P] Name a project you completed or problem you solved + [R] Describe the results you achieved, quantifying when possible". — [Yale: Writing Impactful Resume Bullets](https://ocs.yale.edu/resources/writing-impactful-resume-bullets/)
- **Boston University Engineering [search excerpt]:** avoid "Responsible for…" and "Duties included…", and quantify how many, how large, how frequently. — [BU: Better Bullet Points](https://www.bu.edu/eng/files/2022/07/Better-Bullet-Points-for-Resumes.pdf). **Auburn Engineering [search excerpt]:** start each phrase with a strong action verb and don't repeat verbs. — [Auburn](https://eng.auburn.edu/cdcr/undergraduate/resumes). **UF [search excerpt]:** mirror the posting's language, including specific languages and frameworks. — [UF Technical Resume Guide](https://careerhub.ufl.edu/resources/technical-resume-guide/)
- Event context usable on a CV: hackaTUM is "one of the largest of its kind in the EU" ([hack.tum.de](https://www.hack.tum.de/)); 2025 had about 2,000 applications, 960 selected participants and 247 projects ([TUM CIT, Dec 2025](https://www.cit.tum.de/en/cit/news/article/ten-years-hackatum)).

### Inferences
- **Template entry (English; replace [brackets] with measured values or delete them):**
  **hackaTUM 2026, Siemens Challenge "AI Safety Layer" | Team of 2 | Munich, Nov 2026**
  - Built a fail-closed HTTP safety layer in Python (FastAPI, httpx, Docker) that validates every actuator command an AI agent sends to a simulated data-center controller (10 racks, ~200 sensors, 80 actuators), blocking [N] unsafe commands in a [T]-min plant run with [X] ms median added latency.
  - Designed [K] rule-based safety interlocks prioritising personnel safety over hardware protection; verified them with [M] automated pytest scenarios, including timeout and malformed-input cases.
  - Developed a live 1 Hz monitoring dashboard (Streamlit) and structured JSON decision logs that explain every approval and block.
  - Delivered a [3]-minute live demo and pitch to Siemens judges [; placed X / finalist]; shipped the prototype in ~[30] person-hours using AI-assisted development (Claude Code, OpenAI Codex) with plan-first prompting, test guardrails and code review.
- **German CV variant (if applying in Germany):** "Entwicklung einer fail-closed Sicherheitsschicht (Python, FastAPI, Docker) zur Echtzeit-Prüfung von Aktorbefehlen eines KI-Agenten an eine simulierte Rechenzentrumssteuerung; [N] unsichere Befehle blockiert bei [X] ms Latenz."
- **Framing for mechanical engineers:** connect the work to familiar engineering concepts recruiters recognise, such as safety interlocks, fail-safe design, sensor-based monitoring and human-in-the-loop automation. Present "AI-assisted development" as a skill (tools + verification discipline) rather than claiming expert Python.
- **LinkedIn:** add it to the Projects section with links to a (secret-scanned) public GitHub repo and a 60–90 s demo video, and write a short post on the problem, what you built, one lesson learned and teammate credit. Keep it honest about what was simulated.

### Gaps
- No official LinkedIn guidance or German career-service (e.g., TUM Career Service) guidance on listing hackathon projects was fetched. The LinkedIn and German-CV advice above is my inference.
- The Yale, BU, Auburn and UF guidance comes from search excerpts, not full page reads.

---

## Implications for the hackathon team

### Concrete recommendations
1. **Don't rebuild the starter. Extend it.** Insert one pure `decide(command, state)` function behind the template's transparent proxy. Everything else (rules, tests, logs, dashboard) hangs off that seam.
2. **Fail closed by construction.** Wrap the decision in `asyncio.timeout(budget)` + `try/except Exception`. Any exception, timeout, unknown actuator, malformed payload (override FastAPI's 422 handler) or stale sensor snapshot means BLOCK plus a log line. Forward only on an explicit permit.
3. **Latency discipline.** Use one shared `httpx.AsyncClient` from `lifespan` with explicit timeouts far below 1 s (the default is 5 s), a background 1 Hz sensor snapshot, no blocking calls in `async def`, one Uvicorn worker, and `fastapi run` (0.0.0.0) in Docker. Log `latency_ms` on every decision so p50/p95 can be quoted.
4. **Observability = scoring + demo.** One JSON line per decision (decision, rule_id, human-readable reason, inputs used, latency, policy version). The same data feeds `GET /decisions` and the dashboard.
5. **Dashboard:** Streamlit `@st.fragment(run_every="1s")` in its own container polling `/decisions`. Use big counters, a "last blocks with reasons" table and a latency chart. Skip Grafana (5 s minimum refresh by default, too much setup).
6. **Human safety first.** Spend the first rule-design hour on personnel hazards (80% of the score), then hardware. Mechanical-engineering habits (interlocks, fail-safe defaults, hazard lists) are the team's edge. Write each rule as a table row (trigger, sensor inputs, action, reason text) plus two tests (should block / should permit).
7. **AI workflow:** plan mode first (`Shift+Tab`/`/plan` in both tools); a short shared CLAUDE.md/AGENTS.md; one step + tests per prompt; ask for test output as evidence; `git commit` after every green run; `/code-review` or `/review` before merging; `/clear` after two failed corrections; separate directories or worktrees per person; no new dependencies without checking PyPI; `.env` gitignored and denied to the agent.
8. **Understanding is a deliverable.** Use the Explanatory output style or "quiz me" prompts. Both people must explain the request path, fail-closed behaviour and two rules without the AI.
9. **Time-box:** walking skeleton first; halve the feature list at the midpoint; core feature freeze Saturday evening; backup video recorded before sleep; submit about an hour before the deadline (Sun 10:00 per the homepage agenda, to be verified); at least 3 timed rehearsals Sunday morning; sleep a full block.
10. **Verify the unknowns on day 1:** the project registration deadline (possibly Sat 10:00), the submission platform and its required fields, Siemens' pitch length and plenum format, whether stage-2 plant-run evaluation is worth opting into, and the AI-tool rules.

### Pitfalls to avoid
- `fastapi dev`/`127.0.0.1` in containers; `localhost` instead of the Compose service name; host vs container port mix-ups.
- httpx's 5 s default timeout; a new client per request; `requests` inside `async def`.
- Broad `except: pass` or "return allowed=True on error" patterns that AI tools sometimes write. Every `except` must log and BLOCK.
- Multiple workers with in-memory state; LLM calls in the permit/block hot path.
- Giant AI diffs accepted unread; parallel AI sessions editing the same file; relying on Claude checkpoints instead of git (Bash changes aren't checkpointed).
- Hallucinated packages or APIs (~20% of recommended packages were fake in one study); pasted API keys (AI-assisted commits leak secrets at about twice the baseline per GitGuardian 2026).
- Over-scoping: one robust, well-explained safety layer beats many half-working features. "A narrow demo that works is infinitely better than a broad demo that crashes."

### Presentation hooks
- **"Unsafe means blocked. Unsure means blocked."** A one-line framing of fail-closed design that maps directly to the availability criterion.
- **Live moment:** a dangerous command appears, turns red with a plain-language reason, and the matching JSON log line is shown. Optionally kill the policy or controller live to show it fails closed.
- **Before/after number:** "unsafe commands reaching the plant: N → 0 at X ms median overhead". Quote only measured values.
- **Engineering analogy:** "We treat the AI agent like an untrusted operator; our layer is a software interlock," which connects the team's mechanical-engineering background to the innovation story.
- **Honest AI story:** "Two mechanical engineers, Python beginners, built this in ~30 person-hours with Claude Code and Codex, using plan mode, tests as guardrails and code review." This works for judges, for "what we learned", and later on the CV.
- **Continuity with Siemens' past challenges:** Siemens' 2024 challenge asked for visualizing system state via a digital twin, and 2025 asked to "think like an attacker and a defender". Show the dashboard as the visual anchor, and show an adversarial scenario (agent tries an unsafe sequence) as the defender story.
