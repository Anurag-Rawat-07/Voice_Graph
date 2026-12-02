# Architecture Decision Records (ADR)

Every new dependency, framework, language, service or significant design change gets an ADR here
**before** it lands (CLAUDE.md hard restriction). Number sequentially; never delete an ADR — mark
it "Superseded by ADR-00x" instead.

## Template

```
## ADR-00X: <short title>
- Status: proposed | accepted | superseded by ADR-00Y
- Date: YYYY-MM-DD
- Milestone: Mx

### Context
What problem or force makes a decision necessary?

### Options considered
1. Option A — pros / cons
2. Option B — pros / cons

### Decision
What we chose, in one or two sentences.

### Consequences
What becomes easier, what becomes harder, what we must watch.
```

---

## ADR-001: Free-first providers via OpenAI-compatible APIs

- Status: accepted
- Date: 2026-12-03
- Milestone: M0

### Context
This is a learning project; it must be runnable at zero cost. We need speech-to-text (Whisper) and
two LLM roles (planner, debugger). Providers change quickly and free tiers have rate limits.

### Options considered
1. **Groq (Whisper + LLMs) / Cerebras free tiers via OpenAI-compatible endpoints**, with Ollama as a
   local fallback — free, fast, one client library (`openai` SDK with a custom `base_url`).
2. Paid OpenAI / Anthropic APIs — high quality, but costs money for every experiment.
3. Fully local (whisper.cpp + Ollama) — free and private, but slow on laptops and harder to set up.

### Decision
Use the `openai` Python SDK purely as a client for OpenAI-compatible endpoints. Every base URL,
model name and key comes from env vars (`LLM_BASE_URL`, `PLANNER_MODEL`, `DEBUGGER_MODEL`,
`STT_MODEL`, `GROQ_API_KEY`, `LLM_API_KEY`). Default documentation path: Groq free tier for STT,
Groq or Cerebras for LLMs; Ollama documented as offline fallback.

### Consequences
- Swapping providers is a `.env` change, not a code change.
- Must handle 429 rate limits with retry + backoff and show friendly errors.
- Structured-output support differs per provider/model: the planner must validate and repair
  JSON itself rather than relying on a provider feature.

## ADR-002: SQLite for persistence

- Status: accepted
- Date: 2026-12-03
- Milestone: M0

### Context
We need to persist workflows, runs, step runs and events (for replay over WebSocket), plus notes in
`notes-mcp`. Single user, local machine, low write volume.

### Options considered
1. **SQLite via SQLModel** — zero setup, a single file on a Docker volume, good enough for one user.
2. PostgreSQL — robust concurrency, but another service to run and learn now.
3. JSON files — simplest, but no queries, no transactions.

### Decision
SQLite through SQLModel (SQLAlchemy). `DATABASE_URL` comes from env so moving to PostgreSQL later
is a config change plus a migration ADR.

### Consequences
- One writer at a time: keep transactions short; run sync DB calls off the event loop
  (`asyncio.to_thread`) or in FastAPI sync dependencies.
- No migrations tool yet; `create_all` at startup. Revisit (Alembic) if the schema churns.
- The DB file lives on a named volume; deleting the volume deletes user data (never without asking).
