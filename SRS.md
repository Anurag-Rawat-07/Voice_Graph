# VoiceGraph — Software Requirements Specification (SRS)

| | |
|---|---|
| Version | 1.0 (2026-12-03) |
| Status | Requirements complete; reference implementation available as commented code |
| Scope | Milestones M0–M10 of [docs/ROADMAP.md](docs/ROADMAP.md) |
| Related | [CLAUDE.md](CLAUDE.md) (rules) · [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) · [docs/DECISIONS.md](docs/DECISIONS.md) |

> **How the code is delivered.** Every source file still contains its *stub* (the code that runs
> today) plus, at the bottom, a block titled **`REFERENCE IMPLEMENTATION`** written as comments.
> That block is the full working answer for the file, with an explanation above every function.
> You type it in yourself, milestone by milestone. The reference code was verified in a scratch
> copy of this repo on 2026-12-03 (details in §9.3). Nothing in your working tree runs it yet, so
> `make lint` and `make test` behave exactly as before.

---

## Contents

1. [Introduction](#1-introduction)
2. [Overall description](#2-overall-description)
3. [Functional requirements](#3-functional-requirements)
4. [Non-functional requirements](#4-non-functional-requirements)
5. [External interfaces (HTTP, WebSocket, MCP)](#5-external-interfaces)
6. [Data model](#6-data-model)
7. [Folder structure](#7-folder-structure)
8. [How the project is implemented (file by file)](#8-how-the-project-is-implemented)
9. [Setup, commands and testing](#9-setup-commands-and-testing)
10. [Milestone traceability](#10-milestone-traceability)
11. [Open decisions and known limitations](#11-open-decisions-and-known-limitations)
12. [Glossary](#12-glossary)

---

## 1. Introduction

### 1.1 Purpose

This document specifies **what** VoiceGraph must do (requirements), **how** it is built
(architecture, files and functions) and **how to set it up and test it**. Its readers are the
project owner (a learner building the app by hand), reviewers, and AI agents working under
`CLAUDE.md`.

### 1.2 Product scope

VoiceGraph is a voice-driven workflow automation web app built as a learning project:

1. The user holds a button (or Space), speaks a request and releases.
2. The backend transcribes the audio with Whisper (Groq, OpenAI-compatible API).
3. A *planner* LLM turns the transcript into a **workflow graph**: steps, dependencies and MCP
   tool calls. The graph is validated (allowed tools only, no cycles, at most 15 steps).
4. The user reviews/edits the graph and presses **Run**.
5. An async **executor** runs the graph as a DAG through MCP tools served by the **Docker MCP
   Gateway**: independent steps in parallel, retries for safe steps, and a **human approval** for
   every write or destructive step.
6. The React UI shows every node change colour live over a WebSocket.
7. If a step fails, a *debugger* LLM explains why and suggests new inputs; the user edits and
   retries that one step.
8. Workflows can be saved and run on a cron schedule (risky steps still wait for a human).

Out of scope: multi-user accounts, authentication, multi-process deployment, mobile apps, paid
providers by default.

### 1.3 Definitions

See the [glossary](#12-glossary). Key words: *step*, *workflow*, *run*, *step run*, *event*,
*risk level*, *allowlist*, *approval gate*, *MCP*, *gateway*.

---

## 2. Overall description

### 2.1 Product perspective

```
 Browser (React + React Flow)
   │  HTTP /api/*            WebSocket /ws/runs/{id}
   ▼                          ▲
 FastAPI backend ─────────────┘
   ├─ voice/      audio validation → Groq Whisper (STT)
   ├─ llm/        planner + debugger → OpenAI-compatible LLM (Groq / Cerebras / Ollama)
   ├─ mcp/        tool registry (allowlist) → gateway client
   ├─ workflow/   graph, templating, executor, approvals, events, scheduler
   └─ db/         SQLite (workflows, runs, step runs, events)
                         │ streamable HTTP (MCP)
                         ▼
               Docker MCP Gateway ──► notes-mcp (ours, SQLite) + catalog servers (fetch, …)
```

Networks in Docker Compose: the browser only reaches `frontend` and `backend`; the gateway and
MCP servers live on an internal `tools_net`, so the browser can never call a tool directly.

### 2.2 Users

| User | Needs |
|------|-------|
| Owner / learner | Understand every part; build it step by step; run it for free. |
| Demo viewer | Speak a request and watch the graph run live in under a minute. |

### 2.3 Operating environment

Linux/macOS/Windows with Docker; Python ≥ 3.10 with `uv`; Node LTS with npm; a modern browser
(microphone needs `https` or `localhost`). Free-tier Groq key (STT + LLM) or a local Ollama.

### 2.4 Design and implementation constraints (from CLAUDE.md)

- Model names, base URLs and keys only through `backend/app/config.py` (env vars).
- No real paid API calls in tests; real-provider tests are opt-in (`GATEWAY=1`, `EVALS=1`).
- No write/destructive tool runs without approval; the allowlist check is never removed.
- Transcripts and tool outputs are untrusted **data**, never instructions or code.
- New dependencies, services or MCP servers need the owner's approval and an ADR.
- Functions < 40 lines (Python), components < 150 lines (React), no `any` in TypeScript.
- Every file keeps its learning header (PURPOSE … REFERENCES).

### 2.5 Assumptions and dependencies

- Groq (or another OpenAI-compatible provider) supports `audio.transcriptions` and JSON mode.
- The Docker MCP Gateway exposes a streamable-HTTP endpoint and can proxy `notes-mcp`
  (exact flags must be verified against its docs — see §11).
- One backend process (the event bus and approval futures are in memory).

---

## 3. Functional requirements

Priority: **M** = must, **S** = should, **C** = could. "Milestone" = where it is built.

### 3.1 Voice input

| ID | Requirement | Pri | Milestone |
|----|-------------|-----|-----------|
| FR-1 | Push-to-talk with mouse/touch (hold button) and keyboard (hold Space, not while typing in a field); Escape cancels. | M | M2 |
| FR-2 | Recording auto-stops at 30 s; presses shorter than 300 ms are ignored; the microphone is released after every recording. | M | M2 |
| FR-3 | `POST /api/transcribe` accepts webm/ogg/wav/mp3/mp4 up to `MAX_AUDIO_MB` (10 MB); checks the declared type **and** the file's magic bytes. | M | M2 |
| FR-4 | Errors are specific: 413 too large, 415 wrong type, 422 empty, 429 rate limited, 502/504 provider errors. | M | M2 |
| FR-5 | The transcript appears in an editable text box with a character counter; text over `MAX_TRANSCRIPT_CHARS` is truncated with a warning. | M | M2 |

### 3.2 Planning

| ID | Requirement | Pri | Milestone |
|----|-------------|-----|-----------|
| FR-6 | `POST /api/workflows/plan` turns a transcript into a `Workflow` using only allowlisted tools. | M | M3/M4 |
| FR-7 | The graph is validated: unique ids, known dependencies, no self-dependency, no cycles (with the cycle path reported), ≤ `MAX_STEPS`, and `{{steps.X.output}}` only from ancestors. | M | M3 |
| FR-8 | Invalid LLM output is repaired up to `PLANNER_MAX_REPAIRS` times (the model sees its errors), then rejected with 422 + a short raw excerpt. | M | M3 |
| FR-9 | Risk and approval flags are recomputed from the allowlist; the planner can add approval but never remove it. | M | M3/M4 |
| FR-10 | Prompts are versioned (`PLANNER_PROMPT_VERSION`) and evaluated with 15 cases (`EVALS=1`), target ≥ 12/15. | S | M3 |

### 3.3 Tools (MCP)

| ID | Requirement | Pri | Milestone |
|----|-------------|-----|-----------|
| FR-11 | `notes-mcp` exposes exactly `create_note` (write), `list_notes` (read), `search_notes` (read), `delete_note` (destructive, one note by id). | M | M4 |
| FR-12 | The backend lists and calls tools through the gateway with a timeout on every call; it reconnects if the gateway was down. | M | M4 |
| FR-13 | Only tools in `config/tools_allowlist.yaml` are offered or callable (default deny); `GET /api/tools` lists them with risk levels. | M | M4 |

### 3.4 Execution

| ID | Requirement | Pri | Milestone |
|----|-------------|-----|-----------|
| FR-14 | `POST /api/workflows/{id}/run` returns 202 + `run_id` immediately; at most one active run per workflow (409). | M | M5 |
| FR-15 | Steps run layer by layer; steps in the same layer run in parallel (max `MAX_PARALLEL_STEPS`). | M | M5 |
| FR-16 | Before a call: allowlist check → template resolution → argument schema check → approval gate. | M | M5 |
| FR-17 | Read-only steps retry timeouts/transient errors with exponential backoff; write steps are never retried automatically. | M | M5 |
| FR-18 | A failed step marks its descendants `skipped`; independent branches continue. | M | M5 |
| FR-19 | The whole run is limited to `MAX_RUN_SECONDS`; runs can be cancelled (idempotent). | M | M5 |
| FR-20 | Every state change is persisted as an `Event` and streamed over `WS /ws/runs/{id}`; reconnecting clients replay missed events with no gaps or duplicates. | M | M5 |

### 3.5 Approvals

| ID | Requirement | Pri | Milestone |
|----|-------------|-----|-----------|
| FR-21 | Write/destructive steps pause in `awaiting_approval` and call nothing until a human decides. | M | M5 |
| FR-22 | Only a step that is waiting right now can be approved (409 otherwise); rejection, timeout (`APPROVAL_TIMEOUT_S`) or cancel → `skipped`. | M | M5 |
| FR-23 | The approval dialog focuses "Reject" first and labels destructive confirmation explicitly. | M | M6 |

### 3.6 Live graph UI

| ID | Requirement | Pri | Milestone |
|----|-------------|-----|-----------|
| FR-24 | The plan is drawn as a top-to-bottom graph (dagre); parallel steps side by side. | M | M6 |
| FR-25 | Each node shows name, server/tool, status (colour **and** icon **and** text), risk badge, attempt and duration. | M | M6 |
| FR-26 | Selecting a node shows its arguments (editable before a run, JSON-validated) and output (as text). | M | M6 |
| FR-27 | Edits are saved with `PUT /api/workflows/{id}`; the server re-validates everything. | M | M6 |
| FR-28 | An execution log lists every event; clicking a line selects its step. | S | M6 |

### 3.7 Debugging

| ID | Requirement | Pri | Milestone |
|----|-------------|-----|-----------|
| FR-29 | `POST …/steps/{id}/explain` returns summary, likely cause, category, suggested arguments, confidence. Secrets are redacted before the LLM sees inputs. | M | M7 |
| FR-30 | A suggestion is never applied automatically; "Use suggestion" only fills the editor. | M | M7 |
| FR-31 | `POST …/steps/{id}/retry` re-runs one failed step with edited arguments (all checks + approval again), then its skipped descendants. | M | M7 |

### 3.8 Library and scheduling

| ID | Requirement | Pri | Milestone |
|----|-------------|-----|-----------|
| FR-32 | Save workflows; list saved ones; load one into the graph. | M | M8 |
| FR-33 | Set/clear a 5-field cron schedule; reject invalid or more frequent than every 5 minutes (422). | M | M8 |
| FR-34 | Scheduled runs behave like manual runs (approvals still required; no overlap). | M | M8 |

---

## 4. Non-functional requirements

| ID | Category | Requirement |
|----|----------|-------------|
| NFR-1 | Performance | Spoken sentence → transcript < 3 s on the free tier (measured in `docs/LATENCY.md`). |
| NFR-2 | Performance | Plan for a typical request < 5 s p50; graph status updates appear < 500 ms after the event. |
| NFR-3 | Security | Secrets only in `.env` (git-ignored) and `SecretStr`; never logged (`redact_secrets` processor). |
| NFR-4 | Security | Prompt-injection resistance: transcript wrapped in `<transcript>` (closing tag escaped) and declared as data; tool output enters later steps only via one-pass templating (no `eval`, no re-scanning). |
| NFR-5 | Security | Least privilege: default-deny allowlist; gateway/tools on an internal network; containers run as non-root. |
| NFR-6 | Security | CORS only for `CORS_ORIGINS`; no credentials; no stack traces in API errors. |
| NFR-7 | Reliability | Retries with backoff + jitter on 429/5xx; timeouts on every external call; gateway outage → 503 + "degraded" readiness, not a crash. |
| NFR-8 | Reliability | A terminal `run_finished` event is always emitted (even on cancel/crash). |
| NFR-9 | Accessibility | Keyboard push-to-talk, visible focus, aria-live status, colour never the only cue, reduced-motion respected. |
| NFR-10 | Maintainability | ruff + mypy `--strict` clean; ESLint/tsc strict; small functions/components; learning headers. |
| NFR-11 | Testability | Every external dependency injectable; fakes for STT, LLM and gateway; coverage ≥ 80 % on `app/workflow` and `app/llm`. |
| NFR-12 | Cost | Runs entirely on free tiers or locally (Ollama); tests never call paid APIs. |

---

## 5. External interfaces

### 5.1 HTTP API (prefix `/api`)

| Method & path | Body → Response | Errors | File |
|---|---|---|---|
| `GET /health` | → `{status:"ok", version}` | — | `routes_health.py` |
| `GET /health/ready` | → `{status:"ready"\|"degraded", checks:{database, gateway, tools_count}}` | 503 degraded | `routes_health.py` |
| `GET /tools` | → `ToolInfo[]` (server, name, risk, requires_approval, …) | 503 gateway | `routes_health.py` |
| `POST /transcribe` | multipart `file` → `{text, language, duration_s, warnings[]}` | 413/415/422/429/502/504 | `routes_transcribe.py` |
| `POST /workflows/plan` | `{transcript}` → `Workflow` (201) | 422 (+`raw_excerpt`), 429, 503 | `routes_workflows.py` |
| `GET /workflows/{id}` | → `Workflow` | 404 | `routes_workflows.py` |
| `PUT /workflows/{id}` | `Workflow` → `Workflow` (risk recomputed) | 403/404/422 | `routes_workflows.py` |
| `GET /workflows?saved=true` | → `WorkflowSummary[]` | — | `routes_workflows.py` |
| `POST /workflows/{id}/save` | → `WorkflowSummary` | 404 | `routes_workflows.py` |
| `POST /workflows/{id}/schedule` | `{cron \| null}` → `WorkflowSummary` | 404/422/503 | `routes_workflows.py` |
| `POST /workflows/{id}/run` | → `{run_id}` (202) | 404/409 | `routes_runs.py` |
| `GET /runs/{id}` | → `{run, step_runs[]}` | 404 | `routes_runs.py` |
| `POST /runs/{id}/cancel` | → 202 | 404 | `routes_runs.py` |
| `POST /runs/{id}/steps/{sid}/approve` | `{approved, note?}` → 204 | 409 not waiting | `routes_runs.py` |
| `POST /runs/{id}/steps/{sid}/retry` | `{arguments?}` → 202 | 404/409 | `routes_runs.py` |
| `POST /runs/{id}/steps/{sid}/explain` | → `DebugExplanation` | 404/409 | `routes_runs.py` |

Error mapping lives in one table, `ERROR_STATUS` in `app/main.py`.

### 5.2 WebSocket `GET /ws/runs/{run_id}?after=<seq>`

- Server: subscribe → replay persisted events with `seq > after` → stream live events (skip
  `seq <= last sent`) → close **1000** after `run_finished`. Unknown run → close **4404**. Slow
  client (queue overflow) → close **1013** (client reconnects and replays). Heartbeat
  `{"type":"ping"}` every 20 s.
- Message shape (mirrors `frontend/src/lib/types.ts` `RunEvent`):

```json
{"seq": 7, "run_id": "…", "step_id": "fetch_page", "type": "step_status",
 "payload": {"status": "succeeded", "attempt": 1, "duration_ms": 412, "output_preview": "…"},
 "ts": "2026-12-03T10:00:00+00:00"}
```

| type | payload |
|------|---------|
| `run_started` | `{}` |
| `step_status` | `{status, attempt, duration_ms?, error?, output_preview?}` |
| `approval_requested` | `{risk, tool, server, arguments_preview}` |
| `approval_decided` | `{approved, reason: "user"\|"timeout"\|"cancelled", note}` |
| `step_log` | `{message}` |
| `run_finished` | `{status}` |

### 5.3 MCP

- Transport: streamable HTTP to `MCP_GATEWAY_URL` using the official `mcp` SDK `Client`.
- Calls: `tools/list` (paginated with `next_cursor`), `tools/call` (with `asyncio.wait_for`).
- Results are flattened: `structured_content` if present, otherwise the joined text blocks
  (parsed as JSON when possible). `is_error=True` becomes a failed step, not an exception.

### 5.4 Configuration (environment variables)

Required (no defaults, by design): `GROQ_API_KEY`, `STT_BASE_URL`, `STT_MODEL`, `LLM_BASE_URL`,
`LLM_API_KEY`, `PLANNER_MODEL`, `DEBUGGER_MODEL`, `MCP_GATEWAY_URL`, `DATABASE_URL`.

Optional (defaults in `config.py`): `CORS_ORIGINS` (comma list), `LOG_LEVEL` (INFO),
`STT_TIMEOUT_S` (30), `LLM_TIMEOUT_S` (60), `PLANNER_PROMPT_VERSION` (v1),
`DEBUGGER_PROMPT_VERSION` (v1), `PLANNER_MAX_REPAIRS` (2), `PLANNER_EXAMPLES_PATH`,
`TOOLS_ALLOWLIST_PATH`, `TOOL_CATALOG_TTL_S` (300), `MAX_AUDIO_MB` (10), `MAX_TRANSCRIPT_CHARS`
(2000), `MAX_STEPS` (15), `MAX_RUN_SECONDS` (300), `MAX_PARALLEL_STEPS` (4),
`APPROVAL_TIMEOUT_S` (600). Frontend: `VITE_API_BASE_URL` (public, never a secret).

> The variables that are new in the reference code (`DEBUGGER_PROMPT_VERSION`,
> `PLANNER_EXAMPLES_PATH`, `MAX_PARALLEL_STEPS`, `APPROVAL_TIMEOUT_S`) have defaults, so
> `.env.example` does not need them. Add them to the README configuration table when you
> implement `config.py`.

---

## 6. Data model

### 6.1 Domain models (pydantic, `app/workflow/models.py`)

```
Workflow ─┬─ id (uuid4 hex, server-assigned)  title  transcript  created_at (UTC)
          └─ steps: Step[1..15]
Step ──── id (^[a-z][a-z0-9_]{0,39}$)  name  server  tool  arguments{}  depends_on[]
          risk (read|write|destructive)  requires_approval  timeout_s (1..300)
          retry_policy { max_attempts 1..5, backoff_s, retry_on [timeout, transient] }
```

### 6.2 SQLite tables (SQLModel)

| Table | Columns | Notes |
|-------|---------|-------|
| `workflowrecord` | id PK, title, transcript, steps_json (JSON), created_at, saved, schedule | steps stored as JSON |
| `run` | id PK, workflow_id (idx), status, trigger (manual/schedule), started_at, finished_at | |
| `steprun` | id PK auto, run_id (idx), step_id, status, attempt, input JSON, output JSON, error, duration_ms | one row per (re)try |
| `event` | seq PK auto, run_id (idx), step_id, type, payload JSON, ts | append-only; `seq` = replay cursor |

`notes-mcp` has its own DB: `notes(id, title, body, created_at, updated_at)`.

### 6.3 State machines

```
Step:  pending → (awaiting_approval →) running → succeeded
                                     ↘ failed  (retry_step → running …)
       pending → skipped  (upstream not succeeded, rejected, timed out, cancelled)
Run:   pending → running → succeeded | failed | cancelled
```

---

## 7. Folder structure

```
VoiceGraph/
├── CLAUDE.md, AGENTS.md          agent rules (source of truth)
├── SRS.md                        this document
├── README.md                     overview, quickstart, commands, config
├── Makefile                      setup, dev, up, down, logs, lint, test, test-e2e, fmt, gateway, clean
├── docker-compose.yml            backend, frontend, mcp-gateway, notes-mcp; 2 networks; 2 volumes
├── .env.example                  placeholders only (copy to .env)
├── .pre-commit-config.yaml       ruff, mypy, hygiene hooks
├── .claude/                      Claude Code permissions + slash commands
├── .github/workflows/            ci.yaml (lint/test), e2e.yaml (Playwright), docker-build.yaml
├── config/
│   ├── tools_allowlist.yaml      server → tool → risk (default deny)
│   └── planner_examples.yaml     few-shot examples for the planner prompt
├── docs/                         ROADMAP, ARCHITECTURE, PROGRESS, DECISIONS (ADRs), PROMPTS, LATENCY, LEARNING_NOTES
├── gateway/                      README (how the gateway is configured), servers.md (allowed servers)
├── scripts/                      dev.sh (local dev), seed_demo.sh (demo data)
├── backend/                      FastAPI app (Python, uv)
│   ├── pyproject.toml, uv.lock, Dockerfile, CLAUDE.md
│   ├── app/
│   │   ├── main.py               app factory, lifespan, CORS, error mapping
│   │   ├── config.py             Settings (env vars)
│   │   ├── logging.py            structlog JSON logs, run_id binding, secret redaction
│   │   ├── api/                  __init__ (Services + ServicesDep), routes_health, routes_transcribe,
│   │   │                         routes_workflows, routes_runs, ws_events
│   │   ├── voice/                audio_utils (validation), transcriber (Groq Whisper)
│   │   ├── llm/                  client (factories + backoff), prompts, planner, debugger
│   │   ├── mcp/                  gateway_client (MCP SDK), tool_registry (allowlist + cache)
│   │   ├── workflow/             models, graph, templating, events, approvals, executor, scheduler
│   │   └── db/                   database (engine), repositories
│   └── tests/
│       ├── conftest.py           make_settings, FakeTranscriber, FakeLLM, FakeGateway, fixtures
│       ├── unit/                 one test file per module
│       ├── integration/          test_api.py (fakes), test_gateway.py (GATEWAY=1)
│       └── evals/                planner_cases.yaml + test_planner_evals.py (EVALS=1)
├── mcp-servers/notes-mcp/        our FastMCP server (Python, uv)
│   ├── src/notes_mcp/            storage.py (SQLite), server.py (4 tools + main)
│   └── tests/test_server.py      in-memory FastMCP client tests
└── frontend/                     React + TS (Vite) — package.json generated by SETUP.md
    ├── SETUP.md                  generation steps + reference config files (§8)
    ├── src/
    │   ├── main.tsx, App.tsx
    │   ├── lib/                  types.ts (mirrors backend), api.ts (only fetch), ws.ts (reconnecting WS)
    │   ├── hooks/                useAudioRecorder, useWorkflow, useRunEvents
    │   ├── components/           VoiceRecorder, TranscriptPanel, WorkflowGraph, StepNode, StepInspector,
    │   │                         ExecutionLog, ApprovalDialog, ErrorDebugPanel, WorkflowLibrary
    │   └── styles/index.css      Tailwind + React Flow + status tokens
    └── tests/
        ├── unit/                 *.test.tsx (Vitest + Testing Library) + fixtures.ts
        └── e2e/voice-to-run.spec.ts (Playwright, every backend call mocked)
```

---

## 8. How the project is implemented

Each entry lists the file, its main functions/classes and the idea behind them. The full code,
with an explanation above every function, is in the file's `REFERENCE IMPLEMENTATION` block.

### 8.1 End-to-end flow (one request)

1. **VoiceRecorder** → `useAudioRecorder.start()` (MediaRecorder) → release → `stop()` returns a
   Blob → `api.transcribe(blob)`.
2. **routes_transcribe.transcribe** reads ≤ max+1 bytes → `validate_audio` →
   `GroqWhisperTranscriber.transcribe` (with `with_backoff`) → `TranscriptionResult`.
3. **TranscriptPanel** → "Plan workflow" → `useWorkflow.plan` → `POST /workflows/plan`.
4. **routes_workflows.plan_workflow** → `ToolRegistry.list_allowed()` → `Planner.plan()`
   (build messages → LLM → parse → `validate_graph` → unknown tools? → repair loop →
   `_apply_tool_risk`) → `WorkflowRepository.save`.
5. **WorkflowGraph** renders it (dagre `layout`). "Run" → `useWorkflow.run` (saves edits first) →
   `POST /workflows/{id}/run` → `Executor.start` creates the `Run` and an asyncio task.
6. **Executor.run** → `_execute` (timeout + terminal event) → `_run_layers` → per layer
   `asyncio.gather(_guarded(step) …)` → `_run_step`: allowlist → `resolve_arguments` →
   `validate_arguments` → approval gate → `_call_with_retries` → `GatewayClient.call_tool`.
7. Every change → `_record` → `RunRepository.upsert_step_run` + `EventBus.publish` (persist,
   then fan out) → **ws_events.run_events** → browser `connectRunEvents` → `runEventsReducer` →
   node colours change.
8. Risky step → `ApprovalGate.wait` publishes `approval_requested` → **ApprovalDialog** →
   `POST …/approve` → `ApprovalGate.decide` → the future resolves → the step runs or is skipped.
9. Failed step → **ErrorDebugPanel** → `POST …/explain` (`Debugger.explain`) → user edits →
   `POST …/retry` (`Executor.retry_step`) → the UI reconnects the WebSocket.

### 8.2 Backend (`backend/app`)

| File | Key functions / classes | What and why |
|------|------------------------|--------------|
| `config.py` | `Settings`, `get_settings()` | pydantic-settings reads env vars into typed fields; required provider settings have no defaults; `SecretStr` hides keys; `split_origins` validator turns `"a,b"` into a list; `@lru_cache` builds it once. |
| `logging.py` | `configure_logging`, `get_logger`, `bind_run_context`, `clear_run_context`, `redact_secrets` | structlog pipeline → one JSON object per line; contextvars carry `run_id`/`request_id` into every task; a processor masks secret-looking keys. |
| `main.py` | `create_app(settings, services)`, `build_services`, `shutdown_services`, `register_exception_handlers`, `ERROR_STATUS`, `request_id_middleware` | App factory (no import side effects). Lifespan builds every service in order and stores them in `app.state.services`; a gateway outage only logs a warning. Tests pass ready-made fake services. |
| `api/__init__.py` | `Services` (dataclass), `get_services`, `ServicesDep` | One dependency-injection point for all routes. |
| `api/routes_health.py` | `health`, `ready`, `list_tools` | Liveness (cheap), readiness (DB `SELECT 1` + gateway), allowlisted tools. |
| `api/routes_transcribe.py` | `transcribe` | Bounded read → validate → transcribe → truncate/warn → log `stt_ms`. |
| `api/routes_workflows.py` | `plan_workflow`, `get_workflow`, `update_workflow`, `list_workflows`, `save_workflow`, `schedule_workflow` | Thin routes; `update_workflow` re-checks the allowlist and recomputes risk; schedules are validated before being stored. |
| `api/routes_runs.py` | `start_run`, `get_run`, `cancel_run`, `approve_step`, `retry_step`, `explain_step` | 202 for background work; explain never changes anything. |
| `api/ws_events.py` | `run_events`, `_to_json` | Subscribe-then-replay recipe (no gaps, no duplicates); heartbeat; close codes 1000/1013/4404. |
| `voice/audio_utils.py` | `normalise_content_type`, `sniff_format`, `validate_audio`, `convert_to_wav`, `AudioValidationError` | Cheap checks first; magic bytes beat the client's header; ffmpeg via argument list (no shell). |
| `voice/transcriber.py` | `Transcriber` (Protocol), `GroqWhisperTranscriber`, `TranscriptionResult`, `TranscriptionError`, `make_transcriber` | Structural typing lets fakes replace the real client; provider errors mapped to 429/504/502. |
| `llm/client.py` | `make_llm_client`, `make_stt_client`, `is_retryable`, `with_backoff` | Keys unwrapped only here; one retry helper (backoff × jitter, honours `Retry-After`, never retries 4xx). |
| `llm/prompts.py` | `PLANNER_V1`, `DEBUGGER_V1`, `PROMPTS`, `get_prompt`, `render` | Versioned prompts; `render` uses `str.replace` so JSON braces and user text are never interpreted. |
| `llm/planner.py` | `Planner.plan`, `build_messages`, `parse_draft`, `to_workflow`, `_validate`, `_apply_tool_risk`, `PlanDraft`, `PlannerError` | Generate → validate → repair loop; transcript delimited + escaped; server assigns ids; risk from the allowlist. |
| `llm/debugger.py` | `Debugger.explain`, `validate_suggestion`, `redact`, `DebugExplanation`, `ErrorCategory`, `FALLBACK` | Untrusted data in tagged blocks; one repair, then a fallback (never crashes the UI); suggestions checked against the same tool schema. |
| `mcp/gateway_client.py` | `GatewayClient.connect/close/list_tools/call_tool`, `_flatten`, `GatewayError`, `GatewayTimeoutError` | `mcp.Client(url)` kept open on an `AsyncExitStack`; auto-reconnect; pagination; timeouts. Deliberately does **not** check the allowlist. |
| `mcp/tool_registry.py` | `load_allowlist`, `AllowlistEntry.force_approval`, `ToolRegistry.refresh/list_allowed/get/effective_requires_approval/validate_arguments`, `check_arguments` | Default-deny intersection of gateway tools and the allowlist, cached with a TTL; write/destructive always need approval. |
| `workflow/models.py` | enums, `RetryPolicy`, `Step`, `Workflow`, tables `WorkflowRecord`, `Run`, `StepRun`, `Event` | Validation in the models (id pattern, unique ids, no self-dependency); JSON columns for arguments/outputs. |
| `workflow/graph.py` | `validate_graph`, `find_cycle`, `topological_layers`, `ancestors`, `descendants`, `GraphValidationError` | Pure functions: iterative DFS (white/grey/black) for cycles, Kahn's algorithm by levels for parallel layers. |
| `workflow/templating.py` | `REFERENCE_PATTERN`, `find_references`, `resolve_arguments`, `lookup_path`, `TemplateError` | `{{steps.id.output.0.title}}`; whole-value references keep their type; one pass only (no injection through outputs). |
| `workflow/events.py` | `EventBus.publish/subscribe/replay`, `Subscription` | Persist first, then fan out to bounded per-client queues. |
| `workflow/approvals.py` | `ApprovalGate.wait/decide/cancel_run/pending`, `ApprovalDecision` | asyncio Futures; future registered before announcing; timeout = reject; no pre-approval. |
| `workflow/executor.py` | `Executor.start/run/_execute/_run_layers/_guarded/_run_step/_call_with_retries/cancel/retry_step` | The DAG engine (see §8.1 step 6); semaphore for parallelism; per-step crash guard; `finally` always emits `run_finished`. |
| `workflow/scheduler.py` | `make_trigger`, `WorkflowScheduler.start/shutdown/schedule/unschedule/_fire` | APScheduler `AsyncIOScheduler`; DB is the source of truth; `coalesce`, `max_instances=1`, 5-minute minimum. |
| `db/database.py` | `make_engine`, `create_db_and_tables`, `get_session` | SQLite pragmas (WAL, foreign keys, busy timeout); `StaticPool` for in-memory tests. |
| `db/repositories.py` | `WorkflowRepository`, `RunRepository`, `EventRepository` | All SQL in one place; short sessions; a process-wide lock because calls come from worker threads. |

### 8.3 notes-mcp (`mcp-servers/notes-mcp/src/notes_mcp`)

| File | Key functions | What and why |
|------|---------------|--------------|
| `storage.py` | `NotesStore.create/list_notes/search/get/delete/close`, `_escape_like`, `Note`, `NoteNotFoundError` | stdlib `sqlite3` with `?` placeholders; LIKE wildcards escaped; one connection + lock. |
| `server.py` | `build_server(store)`, `main()` | FastMCP factory: function name = tool name, docstring = description, type hints + `Field` limits = input schema; `ToolError` for clean errors; transport from env (`http` or `stdio`). |

### 8.4 Frontend (`frontend/src`)

| File | Key exports | What and why |
|------|-------------|--------------|
| `lib/types.ts` | `Workflow`, `Step`, `RunEvent` (discriminated union), `StepViewState`, … | Mirrors the backend models (already complete). |
| `lib/api.ts` | `request<T>`, `ApiRequestError`, `getHealth`, `transcribe`, `planWorkflow`, `getWorkflow`, `updateWorkflow`, `listWorkflows`, `saveWorkflow`, `scheduleWorkflow`, `startRun`, `getRun`, `cancelRun`, `approveStep`, `explainStep`, `retryStep` | The only `fetch` in the app; timeouts via `AbortController`; friendly 429 text. |
| `lib/ws.ts` | `connectRunEvents`, `isRunEvent` | Reconnecting WebSocket with backoff + jitter; dedupe by `seq`; type guard for untrusted messages. |
| `hooks/useAudioRecorder.ts` | `useAudioRecorder` | MediaRecorder in a hook; refs for non-render state; always releases the mic. |
| `hooks/useWorkflow.ts` | `useWorkflow` | plan / load / editStep / save / run / cancel / reset; stale-response guard with a request counter. |
| `hooks/useRunEvents.ts` | `runEventsReducer`, `initialRunState`, `useRunEvents` | Pure reducer folds events into node states; effect opens/closes the socket. |
| `components/VoiceRecorder.tsx` | `VoiceRecorder` | Pointer + Space push-to-talk, Escape cancels, aria-live status. |
| `components/TranscriptPanel.tsx` | `TranscriptPanel` | Controlled textarea, counter, Ctrl/Cmd+Enter. |
| `components/WorkflowGraph.tsx` | `layout`, `WorkflowGraph` | dagre positions memoised on the workflow; animated edges into running nodes. |
| `components/StepNode.tsx` | `STATUS_STYLES`, `RISK_STYLES`, `formatDuration`, `StepNodeView`, `StepNode` | One place for status colours; icon + text + colour. |
| `components/StepInspector.tsx` | `JsonView`, `parseArguments`, `StepInspector` | Output as text (React escapes it); argument editor validates on blur. |
| `components/ExecutionLog.tsx` | `formatEvent`, `ExecutionLog` | Exhaustive switch with a `never` check; `role="log"`; follow-scroll. |
| `components/ApprovalDialog.tsx` | `ApprovalDialog` | Native `<dialog>`; Reject focused; explicit destructive label; 409 handled. |
| `components/ErrorDebugPanel.tsx` | `changedKeys`, `ErrorDebugPanel` | Explain → suggest → edit → retry; nothing automatic. |
| `components/WorkflowLibrary.tsx` | `WorkflowLibrary` (+ `useSavedWorkflows`, `ScheduleEditor`) | Saved list, Load/Run, cron editor with presets and inline API errors. |
| `App.tsx` | `App` (+ `useHealth`, `useStepRuns`) | Composition only: three columns, health badge, approval dialog. |

### 8.5 Tests

| Area | Files | Highlights |
|------|-------|-----------|
| Backend fakes | `tests/conftest.py` | `make_settings` (never reads `.env`), `FakeTranscriber`, `FakeLLM` (records prompts), `FakeGateway` (scripted handlers + call log), `fail_then_succeed`, in-memory engine, `services`, `app_client`. |
| Backend unit | `tests/unit/test_*.py` | config, graph, templating, audio, registry, planner (repairs, injection), executor (parallelism, retry, timeout, skip, cancel, event order), approvals (never calls a destructive tool unapproved), repositories, scheduler, debugger. |
| Backend integration | `tests/integration/test_api.py` | health/ready/tools, transcribe 413, plan 201/422, PUT cannot downgrade risk, WS replay+live, 4404, approve 409, explain does not change arguments. |
| Opt-in | `test_gateway.py` (`GATEWAY=1`), `evals/test_planner_evals.py` (`EVALS=1`) | Real gateway / real LLM only when asked. |
| notes-mcp | `tests/test_server.py` | In-memory FastMCP client: exactly 4 tools, search escaping, delete one, limits. |
| Frontend unit | `tests/unit/*.test.tsx` + `fixtures.ts` | Reducer, hooks with mocked `lib/api`/`lib/ws`, every component's key behaviour. |
| E2E | `tests/e2e/voice-to-run.spec.ts` | Fake mic + `page.route` + `page.routeWebSocket`; voice → graph → run; approval dialog. |

---

## 9. Setup, commands and testing

### 9.1 Prerequisites

Git, Docker (with Compose), [`uv`](https://docs.astral.sh/uv/), Node LTS + npm, a free Groq API key
(or Ollama), a browser with a microphone.

### 9.2 Setup

```bash
git clone <your-repo-url> VoiceGraph && cd VoiceGraph
cp .env.example .env              # then fill in real values (never commit .env)
make setup                        # uv sync for backend + notes-mcp (+ npm ci once the frontend exists)

# Frontend (M1, once): follow frontend/SETUP.md — it generates package.json, installs
# Tailwind, React Flow, dagre, Vitest, Testing Library and Playwright, and lists the
# reference vite.config.ts / tests/setup.ts / playwright.config.ts in its section 8.
```

### 9.3 Commands

| Command | What it does | Works today? |
|---------|--------------|--------------|
| `make setup` | install Python deps (and frontend deps when present) | yes |
| `make lint` | ruff + format check + mypy (Python); ESLint once the frontend exists | yes |
| `make test` | pytest for backend + notes-mcp; Vitest once the frontend exists | yes (tests skipped until implemented) |
| `make fmt` | ruff fix + format | yes |
| `make clean` | remove caches/build output (never volumes or DBs) | yes |
| `make dev` | backend (uvicorn --reload) + frontend (vite) without Docker | after M1 (reference in Makefile + `scripts/dev.sh`) |
| `make up` / `make down` / `make logs` | Docker Compose stack | after M1 |
| `make gateway` | start gateway + notes-mcp only | after M4 |
| `make test-e2e` | Playwright (mocked backend) | after M9 |
| `cd backend && uv run uvicorn app.main:create_app --factory --reload` | run the API locally | after M1 |
| `cd backend && GATEWAY=1 uv run pytest -m integration` | tests against a running gateway | after M4 |
| `cd backend && EVALS=1 uv run pytest -m eval` | planner evals with a real (free) LLM | after M3 |
| `curl localhost:8000/api/health` | liveness check | after M1 |
| `curl -F file=@sample.webm localhost:8000/api/transcribe` | manual STT test (uses your key) | after M2 |
| `websocat ws://localhost:8000/ws/runs/<run_id>` | watch a run's events | after M5 |
| `pre-commit run --all-files` | all hooks | after M9 |

**Verification of the reference code (2026-12-03, scratch copy, not your working tree):**
backend `ruff` + `mypy --strict` clean, `pytest` 75 passed / 17 opt-in skipped; notes-mcp
`pytest` 8 passed + mypy clean; frontend `tsc` (strict, `noUncheckedIndexedAccess`) clean,
Vitest 38 passed. A uvicorn smoke test confirmed `/api/health` 200, `/api/health/ready` 503
"degraded" with the gateway down, plan → 503 with a clear message, CORS rejecting unknown
origins. **Not** run: Docker images/compose, the real gateway, real Groq/LLM calls, Playwright.

### 9.4 Implementing a milestone with the reference blocks

1. Read the milestone in `docs/ROADMAP.md` and its "Learning prerequisites".
2. In the module's test file, remove the `pytestmark = pytest.mark.skip(...)` line (or turn
   `it.todo` into real tests) and type the tests from the test file's reference block first.
3. Replace the stub with your own code, using the reference block as the answer key. In
   Python reference blocks, `# [noqa: S101]` means "add `# noqa: S101` back when you uncomment"
   (ruff would otherwise reject an unused noqa inside a comment).
4. Run `make lint && make test`, update README/ROADMAP/PROGRESS, then delete the reference block
   (or keep it until the milestone is done).

---

## 10. Milestone traceability

| Milestone | Requirements | Main files |
|-----------|--------------|-----------|
| M0 Scaffold | — | everything (headers, stubs) — done |
| M1 Skeleton + Compose | NFR-3, NFR-6, NFR-10 | `config.py`, `logging.py`, `main.py`, `routes_health.py`, `main.tsx`, `App.tsx`, `lib/api.ts`, Dockerfiles, compose, Makefile, `dev.sh` |
| M2 Voice in | FR-1…5, NFR-1 | `audio_utils.py`, `transcriber.py`, `llm/client.py`, `routes_transcribe.py`, `useAudioRecorder.ts`, `VoiceRecorder.tsx`, `TranscriptPanel.tsx` |
| M3 Planner + evals | FR-6…10, NFR-4 | `models.py`, `graph.py`, `client.py`, `prompts.py`, `planner.py`, `routes_workflows.py`, evals |
| M4 Tools | FR-11…13, NFR-5 | notes-mcp, `gateway_client.py`, `tool_registry.py`, compose services, `gateway/` |
| M5 Executor | FR-14…22, NFR-7, NFR-8 | models (tables), `database.py`, `repositories.py`, `templating.py`, `events.py`, `executor.py`, `approvals.py`, `routes_runs.py`, `ws_events.py` |
| M6 Live graph | FR-23…28, NFR-9 | `types.ts`, `ws.ts`, `useWorkflow.ts`, `useRunEvents.ts`, `WorkflowGraph.tsx`, `StepNode.tsx`, `StepInspector.tsx`, `ExecutionLog.tsx`, `ApprovalDialog.tsx` |
| M7 Debugging | FR-29…31 | `debugger.py`, prompts v1, `retry_step`, `ErrorDebugPanel.tsx` |
| M8 Safety + schedules | FR-32…34, NFR-4/5 | limits, injection tests, `scheduler.py`, `WorkflowLibrary.tsx`, ARCHITECTURE safety section |
| M9 Testing + CI | NFR-11 | `test_api.py`, all frontend tests, e2e spec, CI workflows, pre-commit |
| M10 Polish | NFR-1/2 | README GIF + diagram, `LATENCY.md`, `seed_demo.sh`, LICENSE (ADR) |

---

## 11. Open decisions and known limitations

| Topic | Status / what to decide |
|-------|-------------------------|
| **PyYAML** | The reference code reads YAML (`load_allowlist`, planner examples, eval cases). PyYAML is only present transitively today. **Ask + ADR**, then `uv add pyyaml` and `uv add --dev types-PyYAML`. |
| **APScheduler typing** | 3.x has no type hints: keep `# type: ignore[import-untyped]` or add a mypy override. |
| **Gateway configuration** | Image flags, how `notes-mcp` is registered and how tool names from several servers are reported must be verified against the Docker MCP Gateway docs; record the result in `gateway/README.md`. `ToolRegistry._match_entry` falls back to tool-name matching. |
| **In-memory run state** | Approval futures, the event fan-out and `retry_step` state live in one process. A restart loses pending approvals (they time out to skipped) and makes old runs non-retryable. Multi-worker would need Redis/Postgres (ADR). |
| **`.env.example`** | Agents cannot edit it (deny rule). The new optional variables have defaults, so no change is required. |
| **Seed script** | `seed_demo.sh` reference uses one `/plan` call (free tier); a fully offline seed would need a "create workflow from JSON" endpoint (decide in M10). |
| **Licence** | Choose in M10 with an ADR. |

---

## 12. Glossary

| Term | Meaning |
|------|---------|
| **MCP** | Model Context Protocol: a standard way for apps to list and call *tools* on *servers*. |
| **Docker MCP Gateway** | One MCP endpoint that fronts many MCP servers running as containers. |
| **Tool** | One callable function on an MCP server, with a JSON input schema. |
| **Allowlist** | `config/tools_allowlist.yaml`: the only tools VoiceGraph may use, each with a risk level. |
| **Risk level** | `read` (safe), `write` (creates/changes data), `destructive` (removes data). |
| **Step** | One tool call in a workflow, with arguments and dependencies. |
| **Workflow** | A DAG of steps planned from one transcript. |
| **DAG** | Directed acyclic graph: arrows, no cycles. |
| **Layer** | Steps whose dependencies are all in earlier layers; they can run in parallel. |
| **Run / step run** | One execution of a workflow / one attempt of one step. |
| **Event** | A persisted, numbered (`seq`) state change streamed to the UI. |
| **Approval gate** | The pause before a write/destructive step until a human decides. |
| **Templating** | `{{steps.<id>.output}}` references that pass one step's output into another. |
| **Prompt injection** | Text (in a transcript or tool output) trying to make the LLM ignore its rules. |
| **Fake** | A small in-memory stand-in for a real service, used in tests. |
