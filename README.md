# VoiceGraph

Speak a request, watch it become a workflow graph, and watch the graph run live through MCP tools.

## Overview

![Demo GIF placeholder — TBD - milestone M10](docs/demo.gif)

VoiceGraph is a voice-driven workflow automation app built as a learning project:

1. You hold a key and speak ("fetch these two pages and save a note comparing them").
2. The backend transcribes the audio with Whisper (Groq, OpenAI-compatible API).
3. A planner LLM turns the transcript into a validated workflow graph of MCP tool calls.
4. You review and edit the graph, then run it. Steps run in parallel where possible, through tools
   served by the Docker MCP Gateway. Risky steps wait for your approval.
5. The graph updates live. If a step fails, an AI debugger explains why and suggests a fix. You
   edit the inputs and retry that step.

**Status: M0 scaffold.** Every file exists with a detailed learning header, but no features work
yet. See [Project status](#project-status).

**Reference implementation:** every source file ends with a commented-out `REFERENCE
IMPLEMENTATION` block (the full code for its milestones, with an explanation above each
function) to use as an answer key while you build each milestone by hand. The requirements,
folder structure and a file-by-file walkthrough are in [SRS.md](SRS.md).

> **Free-first:** the default path costs nothing. Speech-to-text and LLMs run on the **Groq** or
> **Cerebras** free tiers through their OpenAI-compatible APIs. **Ollama** is a local, offline
> fallback for the LLMs. Data is stored in **SQLite** and everything runs on local Docker. Free
> tiers have rate limits; the app retries with backoff. See
> [ADR-001](docs/DECISIONS.md#adr-001-free-first-providers-via-openai-compatible-apis) and
> [ADR-002](docs/DECISIONS.md#adr-002-sqlite-for-persistence).

## Architecture

```
Browser (React + React Flow)
   │  POST /api/transcribe ─────────▶ Groq Whisper (STT)
   │  POST /api/workflows/plan ─────▶ planner LLM (+ allowlisted tool list)
   │  POST /api/workflows/{id}/run
   │  WS   /ws/runs/{run_id}  ◀──── events (persisted in SQLite)
   ▼
FastAPI backend ── executor (async DAG) ── MCP client ──▶ Docker MCP Gateway ──▶ notes-mcp, fetch, …
```

Full design, sequence diagram and safety model: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Prerequisites

| Tool | Why | Needed from |
|------|-----|-------------|
| [uv](https://docs.astral.sh/uv/) | Python env + dependency manager | M0 |
| Python ≥ 3.10 (uv can install it) | backend, notes-mcp | M0 |
| GNU Make, git | task runner, version control | M0 |
| Node.js LTS + npm | frontend | M1 |
| Docker + Docker Compose | full stack, MCP Gateway | M1 / M4 |
| Groq (or Cerebras) free API key | STT + LLM | M2 / M3 |
| Ollama (optional) | offline LLM fallback | M3 |

## Quickstart

What works today (M0):

```bash
make setup   # uv sync in backend/ and mcp-servers/notes-mcp/
make lint    # ruff check + format check + mypy
make test    # pytest: every test is collected and skipped until its milestone
```

The full free-path quickstart (`cp .env.example .env`, add your Groq key, `make up`, open the
frontend) is TBD - milestone M1.

## Commands

Only commands that work today are listed. The table grows as milestones land.

| Command | What it does | Status |
|---------|--------------|--------|
| `make setup` | `uv sync` for backend and notes-mcp (plus `npm ci` once the frontend exists) | verified M0 |
| `make lint` | ruff lint + format check + mypy for both Python projects | verified M0 |
| `make test` | pytest for both Python projects (tests skipped until implemented) | verified M0 |
| `make fmt` | ruff autofix + format | (untested) |
| `make clean` | remove Python caches and frontend build output (never volumes or DBs) | (untested) |
| `cd backend && uv run pytest` | backend tests only | verified M0 |
| `cd backend && uv run ruff check .` | backend lint only | verified M0 |

`make dev`, `make up`, `make down`, `make logs` (M1), `make gateway` (M4) and `make test-e2e` (M9)
exist in the Makefile but only print "TBD".

## Configuration

Copy `.env.example` to `.env` and fill in values. **Never commit `.env`.** Each variable is
documented in `backend/app/config.py`.

| Variable | Purpose | Example / default | Required |
|----------|---------|-------------------|----------|
| `GROQ_API_KEY` | Key for Groq speech-to-text | `<GROQ_API_KEY>` | M2 |
| `STT_BASE_URL` | OpenAI-compatible STT base URL | `<STT_BASE_URL>` | M2 |
| `STT_MODEL` | Whisper model id | `<STT_MODEL>` | M2 |
| `LLM_BASE_URL` | OpenAI-compatible LLM endpoint (Groq, Cerebras, Ollama) | `<LLM_BASE_URL>` | M3 |
| `LLM_API_KEY` | Key for the LLM endpoint (any string for Ollama) | `<LLM_API_KEY>` | M3 |
| `PLANNER_MODEL` | Model id for the planner | `<PLANNER_MODEL>` | M3 |
| `DEBUGGER_MODEL` | Model id for the debugger | `<DEBUGGER_MODEL>` | M7 |
| `MCP_GATEWAY_URL` | Streamable-HTTP URL of the Docker MCP Gateway | `<MCP_GATEWAY_URL>` | M4 |
| `DATABASE_URL` | SQLAlchemy database URL (SQLite) | `<DATABASE_URL>` | M5 |
| `CORS_ORIGINS` | Comma-separated allowed browser origins | `<CORS_ORIGINS>` | M1 |
| `MAX_AUDIO_MB` | Max upload size | `10` | no |
| `MAX_STEPS` | Max steps per workflow | `15` | no |
| `MAX_TRANSCRIPT_CHARS` | Max transcript length sent to the planner | `2000` | no |
| `MAX_RUN_SECONDS` | Max wall-clock time per run | `300` | no |

## Using the app

TBD - milestone M6. Planned flow: hold **Space** (or the mic button) to talk → edit the transcript
→ **Plan** → review/edit the graph → **Run** → approve risky steps → on failure open the debug
panel → edit inputs → **Retry step**.

## Adding an MCP server

TBD - milestone M4. Summary of the planned process: ask first (CLAUDE.md rule), add the server to
`gateway/servers.md` with its risk, enable it in the gateway (`gateway/README.md`), then add its
tools with risk levels to `config/tools_allowlist.yaml`. Tools that are not allowlisted are
ignored.

## Testing

- Unit tests use fakes and mocks only. Nothing calls a paid API. Run them with `make test`.
- Integration tests against a real gateway are opt-in: `GATEWAY=1 uv run pytest -m integration`
  (untested, M4).
- Planner evals against a real LLM are opt-in: `EVALS=1 uv run pytest -m eval` (untested, M3).
- Frontend unit tests (Vitest) and e2e tests (Playwright): TBD - milestone M6 / M9.

## Troubleshooting

- **Microphone permission denied:** TBD - milestone M2 (browser site settings; `localhost` counts
  as a secure context).
- **CORS errors:** TBD - milestone M1 (`CORS_ORIGINS` must include the frontend URL).
- **429 rate limits on free tiers:** TBD - milestone M3 (the app retries with backoff; wait, or
  switch provider in `.env`).
- **Gateway not reachable / no tools listed:** TBD - milestone M4 (see `gateway/README.md`).

## Project status

- [x] M0 Scaffold
- [ ] M1 Skeleton apps + Docker Compose
- [ ] M2 Voice in (recorder + /transcribe)
- [ ] M3 Planner + eval set
- [ ] M4 Tools (notes-mcp, gateway, MCP client, registry)
- [ ] M5 Executor + events + SQLite
- [ ] M6 Live graph UI
- [ ] M7 Debugging (error panel, AI explanation, retry step)
- [ ] M8 Safety + saved and scheduled workflows
- [ ] M9 Testing + CI/CD
- [ ] M10 Portfolio polish

Details: [docs/ROADMAP.md](docs/ROADMAP.md) · Session log: [docs/PROGRESS.md](docs/PROGRESS.md)

## Latency results

TBD - milestone M10. The method and raw numbers are in [docs/LATENCY.md](docs/LATENCY.md).

## Learning notes

This is a learning project. My notes and guiding questions for each milestone are in
[docs/LEARNING_NOTES.md](docs/LEARNING_NOTES.md). Prompt design notes are in
[docs/PROMPTS.md](docs/PROMPTS.md). The full specification and implementation guide is
[SRS.md](SRS.md).

## License

TBD - milestone M10 (to be chosen and recorded as an ADR).
