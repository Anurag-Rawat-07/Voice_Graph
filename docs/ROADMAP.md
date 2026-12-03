# VoiceGraph Roadmap

Each milestone is small enough for a few sessions. Work top to bottom; `/next-milestone` picks the
first milestone with an unchecked task. A milestone is done only when **every** box is ticked,
its "Definition of done" holds and its "Commands that must work" pass (CLAUDE.md: never mark done
while any test, lint or type check fails).

To find the files a milestone owns: `grep -rl "MILESTONE: M4" .`

**Reference implementation:** each file ends with a commented `REFERENCE IMPLEMENTATION` block
(verified in a scratch copy on 2026-12-03; see [SRS.md](../SRS.md) section 9). The boxes below
stay unticked until YOU implement the code in the live files and every check passes.

Learning phases referenced from file headers ("LEARN FIRST … see ROADMAP Mx") are the
"Learning prerequisites" lists below; take notes under the same heading in `LEARNING_NOTES.md`.

---

## M0 — Scaffold

**Goal:** a complete, documented skeleton: every folder and file exists with a learning header,
Python projects install, tests are collected (and skipped), one commit exists.

**Learning prerequisites:** git basics; what `uv` does (virtualenvs, lockfile); reading a
`pyproject.toml`; what pytest markers/skip mean; Claude Code permissions and slash commands.

- [x] Create folder structure and every file with a learning header
- [x] Write CLAUDE.md, AGENTS.md and folder CLAUDE.md files
- [x] Write `.claude/settings.json`, `.claude/README.md` and slash commands
- [x] Write docs (ROADMAP, ARCHITECTURE, PROGRESS, DECISIONS, LEARNING_NOTES, PROMPTS, LATENCY)
- [x] Valid `backend/pyproject.toml` and `mcp-servers/notes-mcp/pyproject.toml`
- [x] `uv sync`, `uv run pytest` (collected + skipped), `uv run ruff check .` pass in both projects
- [x] `git init` + one commit `chore: scaffold project`

**Definition of done:** checks above pass; README describes only what works today.

**Commands that must work:** `make setup`, `make lint`, `make test` (Python parts).

---

## M1 — Skeleton apps + Docker Compose

**Goal:** a "hello world" end to end: FastAPI serves `/api/health`, the Vite React app renders the
three-column layout and shows backend health, everything starts with `docker compose up`.

**Learning prerequisites:** FastAPI app factory + routers + lifespan; pydantic-settings and env
vars; structlog basics; Vite + React + TypeScript project layout; Tailwind setup; Dockerfiles
(multi-stage, non-root users); Docker Compose services, networks, volumes, healthchecks; CORS.

- [ ] Implement `config.py` (`Settings`, `get_settings`) + `test_config.py`
- [ ] Implement `logging.py` (JSON logs, `run_id` binding)
- [ ] Implement `main.py` `create_app` + `routes_health.py` (`GET /api/health`, `/api/health/ready`)
- [ ] Run the commands in `frontend/SETUP.md`; implement `main.tsx`, `App.tsx` layout, `lib/api.ts` health call
- [ ] Make the backend and frontend Dockerfiles build; wire `docker-compose.yml` (backend + frontend)
- [ ] Implement Makefile targets `dev`, `up`, `down`, `logs`, `fmt`; `scripts/dev.sh`
- [ ] README: Quickstart + Commands verified

**Definition of done:** `make up` → open the frontend → health badge is green; lint/type/tests clean.

**Commands that must work:** `make setup`, `make dev`, `make up`, `make down`, `make lint`,
`make test`, `curl localhost:8000/api/health`.

---

## M2 — Voice in (recorder + /transcribe)

**Goal:** hold a key or button, speak, release, and see the transcript in an editable panel.

**Learning prerequisites:** MediaRecorder API + `getUserMedia` permissions; Blob/FormData uploads;
FastAPI `UploadFile` and python-multipart; audio containers/codecs (webm/opus); the Groq
OpenAI-compatible audio transcription endpoint; async httpx timeouts; protocols for swappable
implementations; mocking HTTP with respx.

- [ ] `audio_utils.py`: content-type + size validation (10 MB), optional ffmpeg conversion + tests
- [ ] `transcriber.py`: `Transcriber` protocol + `GroqWhisperTranscriber` (+ optional `LocalWhisperTranscriber`)
- [ ] `routes_transcribe.py`: `POST /api/transcribe` with limits and clear errors
- [ ] `useAudioRecorder.ts`: push-to-talk, max duration, permission errors + tests
- [ ] `VoiceRecorder.tsx` + `TranscriptPanel.tsx` (keyboard accessible) + tests
- [ ] Measure and record STT latency in `docs/LATENCY.md`

**Definition of done:** a spoken sentence appears as text in < 3 s on the free tier; oversized or
wrong-type audio returns a 4xx with a helpful message; all tests mocked.

**Commands that must work:** `make test`, `curl -F file=@sample.webm localhost:8000/api/transcribe`
(manual, uses your Groq key).

---

## M3 — Planner + eval set

**Goal:** turn a transcript into a validated `Workflow` graph using the live (or fake) tool list.

**Learning prerequisites:** Pydantic models + JSON Schema; structured/JSON output from LLMs;
prompt design (system prompt, few-shot, versioning); prompt injection and why transcripts are
untrusted data; DAG basics (nodes, edges, cycles, topological sort); evaluation sets for LLM apps.

- [ ] `workflow/models.py`: Workflow, Step, enums (pydantic first; SQLModel tables come in M5)
- [ ] `workflow/graph.py`: validation, cycle detection, topological layers + tests
- [ ] `llm/client.py`: OpenAI-compatible client factory from settings
- [ ] `llm/prompts.py` + `docs/PROMPTS.md`: planner prompt v1 with few-shot from `config/planner_examples.yaml`
- [ ] `llm/planner.py`: JSON-schema output, validation, repair retries + `test_planner.py` (invalid JSON cases)
- [ ] `routes_workflows.py`: `POST /api/workflows/plan` (in-memory storage for now)
- [ ] `tests/evals/planner_cases.yaml` (15 cases) + `test_planner_evals.py` (opt-in `EVALS=1`)

**Definition of done:** planner returns a valid graph for ≥ 12/15 eval cases on the free model;
invalid LLM output is repaired or rejected with a clear error; max 15 steps enforced.

**Commands that must work:** `make test`, `EVALS=1 uv run pytest -m eval` (manual, real LLM).

---

## M4 — Tools (notes-mcp, gateway, MCP client, registry)

**Goal:** the backend can list and call real MCP tools through the Docker MCP Gateway, including
our own notes server, filtered by the allowlist.

**Learning prerequisites:** Model Context Protocol concepts (servers, tools, JSON-schema inputs,
transports: stdio vs streamable HTTP); FastMCP server authoring; Docker MCP Toolkit / Gateway and
catalog; secrets in the gateway; allowlists and least privilege; caching with TTL.

- [ ] `notes-mcp`: `storage.py` (SQLite) + `server.py` tools + `test_server.py`
- [ ] notes-mcp Dockerfile builds; add it to the gateway (see `gateway/README.md`)
- [ ] `mcp/gateway_client.py`: connect over streamable HTTP, list tools, call tool with timeout
- [ ] `mcp/tool_registry.py`: merge tool catalog with `config/tools_allowlist.yaml` + tests
- [ ] Planner uses the registry's allowed tool list; `test_gateway.py` (opt-in `GATEWAY=1`)
- [ ] Compose services `mcp-gateway` and `notes-mcp`; `make gateway` target
- [ ] Fill `gateway/servers.md` with the servers actually enabled

**Definition of done:** `GET /api/tools` (or the ready endpoint) shows allowed tools with risk
levels; unknown tools are rejected; notes-mcp tests pass.

**Commands that must work:** `make gateway`, `make up`, `GATEWAY=1 uv run pytest -m integration`.

---

## M5 — Executor + events + SQLite

**Goal:** run a workflow as a DAG — parallel layers, retries, timeouts, cancellation — persisting
every state change as an Event and streaming it over WebSocket.

**Learning prerequisites:** asyncio tasks, `gather`/`TaskGroup`, `wait_for`, cancellation;
retry with exponential backoff + jitter; event sourcing basics; SQLModel/SQLAlchemy sessions with
SQLite; WebSockets in FastAPI; safe string templating (no `eval`).

- [ ] `workflow/models.py`: SQLModel tables for Workflow, Run, StepRun, Event
- [ ] `db/database.py` + `db/repositories.py` + tests
- [ ] `workflow/templating.py`: resolve `{{steps.<id>.output}}` safely + tests
- [ ] `workflow/events.py`: in-process bus + persistence
- [ ] `workflow/executor.py`: layers in parallel, retry policy, timeout, failure propagation (downstream → skipped), cancel + `test_executor.py`
- [ ] `workflow/approvals.py`: pause/resume + `test_approvals.py` (destructive never runs unapproved)
- [ ] `routes_runs.py` (run, cancel, approve) + `ws_events.py` (replay then live)

**Definition of done:** a 3-layer workflow with a parallel layer runs against fakes; events are
replayed on reconnect; destructive steps wait for approval; all tests pass.

**Commands that must work:** `make test`, `websocat ws://localhost:8000/ws/runs/<id>` (manual).

---

## M6 — Live graph UI

**Goal:** the plan appears as a graph; when you run it, nodes change colour live.

**Learning prerequisites:** React Flow nodes/edges/custom nodes; dagre layout; React hooks,
`useReducer` for event streams; WebSocket reconnect with backoff; TypeScript discriminated unions.

- [ ] `lib/types.ts` mirrors backend models; `lib/ws.ts` reconnecting client + tests
- [ ] `useWorkflow.ts` (plan, update, run) + `useRunEvents.ts` (events → node states) + tests
- [ ] `WorkflowGraph.tsx` with dagre auto-layout; `StepNode.tsx` status colours, risk badge, duration
- [ ] `StepInspector.tsx` JSON viewer; `ExecutionLog.tsx`
- [ ] `ApprovalDialog.tsx` wired to `POST /approve`
- [ ] Edit the graph before running (`PUT /api/workflows/{id}`)

**Definition of done:** voice → plan → run shows live status for every node, including
awaiting_approval and skipped; keyboard accessible.

**Commands that must work:** `npm run lint`, `npm run test`, `npm run build`, `make up`.

---

## M7 — Debugging (error panel, AI explanation, retry step)

**Goal:** when a step fails, ask the debugger LLM why, see a suggested fix, edit inputs, retry
just that step.

**Learning prerequisites:** error taxonomies (user error vs tool error vs transient); prompt design
for explanations; never auto-applying LLM suggestions; idempotency and single-step retry; JSON
editing UX.

- [ ] `llm/debugger.py` + prompt v1 in `prompts.py` + tests with mocked LLM
- [ ] `POST /api/runs/{run_id}/steps/{step_id}/explain` and `/retry`
- [ ] Executor supports retrying one failed step and resuming dependants
- [ ] `ErrorDebugPanel.tsx`: explanation, suggested fix diff, edit + retry + tests
- [ ] Record debugger prompt versions in `docs/PROMPTS.md`

**Definition of done:** a deliberately broken step can be explained, fixed by editing inputs, and
retried; the suggested fix is never applied without a click.

**Commands that must work:** `make test`, `npm run test`.

---

## M8 — Safety + saved and scheduled workflows

**Goal:** harden the safety model and let users save workflows and run them on a schedule.

**Learning prerequisites:** threat modelling (prompt injection, confused deputy, data exfiltration);
rate limiting; APScheduler triggers and job stores; cron expressions; audit logs.

- [ ] Enforce limits: audio size, transcript length, steps per workflow, total run time
- [ ] Approval required for every write/destructive step regardless of planner output (tests)
- [ ] Prompt-injection tests: transcript/tool output asking to "ignore instructions" changes nothing
- [ ] Save/list workflows (`routes_workflows.py`) + `WorkflowLibrary.tsx`
- [ ] `workflow/scheduler.py` + schedule endpoint; scheduled runs that need approval wait
- [ ] Document the safety model in `docs/ARCHITECTURE.md` (update if changed)

**Definition of done:** all safety tests pass; a saved workflow runs on a cron schedule; scheduled
destructive steps never run unattended.

**Commands that must work:** `make test`, `make up`.

---

## M9 — Testing + CI/CD

**Goal:** confidence on every push: lint, types, unit, integration (fakes), e2e (mocked), images.

**Learning prerequisites:** test pyramid; fakes vs mocks; Playwright (fake media devices, route
mocking); GitHub Actions jobs, caching, matrices; pre-commit; Docker build in CI.

- [ ] `tests/integration/test_api.py` end-to-end with fakes
- [ ] Frontend unit tests filled for every hook and component
- [ ] `tests/e2e/voice-to-run.spec.ts` with fake audio + mocked transcription
- [ ] `.github/workflows/ci.yaml`, `e2e.yaml`, `docker-build.yaml` green
- [ ] `make test-e2e`; pre-commit installed and passing
- [ ] Coverage report; target ≥ 80 % on `app/workflow` and `app/llm`

**Definition of done:** CI green on a clean clone; e2e covers voice → graph → run.

**Commands that must work:** `make lint`, `make test`, `make test-e2e`, `pre-commit run --all-files`.

---

## M10 — Portfolio polish

**Goal:** a repo someone can understand in two minutes.

**Learning prerequisites:** measuring latency (p50/p95); writing a good README; recording GIFs;
architecture diagrams.

- [ ] Demo GIF in README (voice → graph → live run → debug)
- [ ] Final architecture diagram in `docs/ARCHITECTURE.md` and README
- [ ] Latency table filled in `docs/LATENCY.md` and summarised in README
- [ ] `scripts/seed_demo.sh` creates demo notes + a saved workflow
- [ ] Learning notes summary + "what I would do next" section
- [ ] Choose and add a LICENSE (ADR)

**Definition of done:** a fresh clone → `make setup && make up` → demo works with free providers.

**Commands that must work:** every command in README is verified.
