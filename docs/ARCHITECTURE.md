# VoiceGraph Architecture

Status: design document written at M0. Update it whenever the design changes (CLAUDE.md rule).

## 1. Components

```
┌──────────────────────────── Browser (frontend/, React + Vite) ─────────────────────────────┐
│  VoiceRecorder ─ TranscriptPanel │ WorkflowGraph (React Flow + dagre) │ ExecutionLog        │
│  useAudioRecorder                │ StepNode, StepInspector            │ ErrorDebugPanel     │
│                                  │ ApprovalDialog                     │ WorkflowLibrary     │
│                 lib/api.ts (REST)            lib/ws.ts (WebSocket, reconnect)              │
└───────────────────────┬─────────────────────────────────┬──────────────────────────────────┘
                        │ HTTP /api/*                     │ WS /ws/runs/{run_id}
┌───────────────────────▼─────────────────────────────────▼──────────────────────────────────┐
│ backend/ (FastAPI)                                                                         │
│  api/        routes_health · routes_transcribe · routes_workflows · routes_runs · ws_events│
│  voice/      Transcriber protocol → GroqWhisperTranscriber (OpenAI-compatible audio API)   │
│  llm/        client factory · planner · debugger · prompts (versioned)                     │
│  mcp/        gateway_client (MCP SDK, streamable HTTP) · tool_registry (+ allowlist)       │
│  workflow/   models · graph · templating · executor · approvals · events · scheduler       │
│  db/         SQLModel engine + repositories (SQLite)                                       │
└──────────┬────────────────────────────┬──────────────────────────────┬─────────────────────┘
           │ HTTPS (OpenAI-compatible)  │ MCP streamable HTTP          │ SQL
   ┌───────▼────────┐          ┌────────▼─────────────┐        ┌───────▼───────┐
   │ Groq / Cerebras│          │ Docker MCP Gateway   │        │ SQLite file   │
   │ / Ollama       │          │  ├ catalog servers   │        │ (volume)      │
   │ (STT + LLM)    │          │  │ (fetch, github…)  │        └───────────────┘
   └────────────────┘          │  └ notes-mcp (ours)  │
                               └──────────────────────┘
```

## 2. Sequence of a voice request

```
User      Frontend             Backend                    LLM/STT          Gateway/Tools     SQLite
 │ hold key │                    │                          │                   │               │
 │─────────▶│ MediaRecorder      │                          │                   │               │
 │ release  │ (webm/opus blob)   │                          │                   │               │
 │          │ POST /api/transcribe ─▶ validate size/type    │                   │               │
 │          │                    │───── audio ─────────────▶│ Whisper           │               │
 │          │◀──── transcript ───│◀──── text ───────────────│                   │               │
 │ edit txt │                    │                          │                   │               │
 │          │ POST /api/workflows/plan ─▶ registry.list_allowed() ─────────────▶│ tools/list    │
 │          │                    │───── prompt + tools ────▶│ planner LLM       │               │
 │          │                    │◀──── JSON workflow ──────│                   │               │
 │          │                    │ validate (pydantic, DAG, allowlist, limits) ─┼──────────────▶│ save
 │          │◀── Workflow graph ─│                          │                   │               │
 │ review/  │ PUT /api/workflows/{id} (optional edits)      │                   │               │
 │ edit     │ POST /api/workflows/{id}/run ─▶ create Run    │                   │               │
 │          │ WS /ws/runs/{run_id} ◀─ replay past events ───┼───────────────────┼───────────────│
 │          │                    │ executor: for each topological layer (parallel):            │
 │          │                    │   resolve {{steps.x.output}} → check risk → (await approval)│
 │          │                    │   call_tool ────────────────────────────────▶│ tools/call    │
 │          │◀── Event(step_*) ──│   persist Event ──────────────────────────────┼──────────────▶│
 │          │ node colours update│                          │                   │               │
 │ on fail: │ POST /api/runs/{r}/steps/{s}/explain ────────▶│ debugger LLM      │               │
 │          │◀── explanation + suggested fix (never auto-applied)               │               │
 │ edit+retry POST /api/runs/{r}/steps/{s}/retry ─▶ re-run that step, resume dependants         │
```

## 3. Data model (backend/app/workflow/models.py)

| Entity | Fields |
|--------|--------|
| Workflow | id, title, transcript, steps[], created_at |
| Step | id, name, tool, server, arguments (may reference `{{steps.<id>.output}}`), depends_on[], risk: read \| write \| destructive, requires_approval, retry_policy, timeout_s |
| Run | id, workflow_id, status, started_at, finished_at |
| StepRun | run_id, step_id, status, attempt, input, output, error, duration_ms |
| Event | run_id, step_id?, type, payload, ts |

Step statuses: `pending → running → succeeded | failed`, plus `awaiting_approval` (before running a
write/destructive step) and `skipped` (an upstream step failed or the run was cancelled).

```
            ┌──────────────────────┐ approve
 pending ──▶│ awaiting_approval    │────────▶ running ──▶ succeeded
    │       └──────────┬───────────┘             │
    │                  │ reject                  └──▶ failed ──(retry)──▶ running
    │                  ▼                                 │
    └──────────────▶ skipped ◀──── upstream failed ──────┘
```

## 4. Execution model

- `graph.topological_layers()` groups steps into layers; steps in one layer have no dependency on
  each other and run concurrently (`asyncio.TaskGroup`), bounded by a semaphore.
- Each step: resolve templates → registry lookup (must be allowlisted) → approval gate if
  write/destructive → `call_tool` with `timeout_s` → retry per `retry_policy` on transient errors.
- A failed step marks all transitive dependants `skipped`; independent branches keep running.
- Every transition emits an `Event`, persisted first, then published to WebSocket subscribers;
  a reconnecting client receives a replay of past events, then live ones.

## 5. Safety model

1. **Allowlist:** `config/tools_allowlist.yaml` lists every callable `server/tool` with a risk
   level. Tools not listed are never offered to the planner and never executed.
2. **Approval is computed, not trusted:** `requires_approval = planner_flag OR risk in {write,
   destructive}` using the allowlist risk, so the planner cannot downgrade a risky step.
3. **Untrusted data:** transcripts and tool outputs are data. They are placed in clearly delimited
   prompt sections, never executed, and template substitution only inserts values into tool
   arguments (no `eval`, no format-string execution, no new steps from tool output).
4. **Limits:** audio ≤ `MAX_AUDIO_MB` (10 MB), transcript ≤ `MAX_TRANSCRIPT_CHARS`, steps ≤
   `MAX_STEPS` (15), per-step `timeout_s`, total run ≤ `MAX_RUN_SECONDS`.
5. **Least privilege for tools:** only servers in `gateway/servers.md` are enabled; filesystem
   servers get one scoped directory; secrets are managed by the gateway, not the backend.
6. **Debugger suggestions are never auto-applied:** the user edits and clicks retry.
7. **Secrets:** only in `.env` (git-ignored); logs never include keys or full audio.

## 6. Deployment (docker-compose.yml)

`frontend` (Vite dev / nginx) → `backend` (uvicorn) → `mcp-gateway` (Docker MCP Gateway,
streamable HTTP) → `notes-mcp` + catalog servers. SQLite lives on a named volume. See comments in
`docker-compose.yml`.
