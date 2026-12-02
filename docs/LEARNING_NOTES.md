# Learning notes

One heading per roadmap phase. Under each: guiding questions to answer **in your own words** before
or while implementing. Agents may add summaries here only when you ask (`/explain` offers it).

## M0 — Scaffold
- What does `uv sync` do differently from `pip install -r requirements.txt`? What is `uv.lock` for?
- Why do tests get *collected* but *skipped* right now, and what would a collection *error* mean?
- What do Claude Code `allow` / `deny` rules protect against? What do they not protect against?

## M1 — Skeleton apps + Docker Compose
- What is an app factory and why does it make testing easier?
- How does pydantic-settings map env vars to typed fields? What happens when one is missing?
- What does CORS protect, and why does the browser (not the server) enforce it?
- Why use multi-stage Docker builds and a non-root user?
- How do Compose services find each other by name? What is a healthcheck for?

## M2 — Voice in
- How does `MediaRecorder` produce chunks, and what is inside a webm/opus file?
- Why must the server validate size and content-type even if the browser already does?
- What is a Python `Protocol`, and how does it let tests swap the real transcriber for a fake?
- What happens if the user denies microphone permission? How do you show that accessibly?

## M3 — Planner + eval set
- How does a Pydantic model become a JSON Schema, and how do you give that to an LLM?
- What is a "repair retry"? When should you stop retrying?
- What is prompt injection? Give an example transcript that tries it. Why is it harmless here?
- How do you detect a cycle in a graph? What is a topological layer?
- Why is an eval set different from a unit test?

## M4 — Tools (MCP)
- What are the MCP roles (host, client, server)? What is a tool's input schema?
- stdio vs streamable HTTP transport: when would you use each?
- What does the Docker MCP Gateway add on top of a single MCP server (isolation, secrets, catalog)?
- Why is the allowlist kept in our repo rather than trusting the gateway's tool list?

## M5 — Executor + events + SQLite
- What is the difference between `asyncio.gather` and `asyncio.TaskGroup` on failure?
- How does cancellation propagate through awaits? What must a `finally` block do?
- Why persist an event *before* publishing it to WebSocket subscribers?
- How do you substitute `{{steps.a.output}}` safely without `eval`?
- What is exponential backoff with jitter and why add jitter?

## M6 — Live graph UI
- How does React Flow represent nodes/edges? What does dagre compute?
- Why use a reducer to fold an event stream into node states?
- How should a WebSocket client reconnect without duplicating events?

## M7 — Debugging
- What information does a debugger LLM need, and what must you redact before sending it?
- Why should suggested fixes never be auto-applied?
- What makes a step safe to retry (idempotency)?

## M8 — Safety + saved/scheduled workflows
- List three threats to this app and the control that mitigates each.
- How does a scheduled run handle a step that needs approval when nobody is watching?
- What is a cron expression? Write one for "weekdays at 09:00".

## M9 — Testing + CI/CD
- Draw the test pyramid for this repo. Which tests use fakes, which mocks, which real services?
- How does Playwright fake a microphone?
- What runs in CI on every push vs on tags?

## M10 — Portfolio polish
- How do you measure p50/p95 latency, and why not just the average?
- What would you change if this had 1,000 users?
