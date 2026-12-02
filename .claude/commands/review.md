---
description: Review the current git diff against every CLAUDE.md restriction and standard
---

# /review

1. Run `git status` and `git diff` (plus `git diff --staged`). If `$ARGUMENTS` names a commit range,
   review that instead (`git diff $ARGUMENTS`).
2. Read `CLAUDE.md` and the folder `CLAUDE.md` for every folder touched by the diff.
3. Check the diff and output this checklist, marking each line ✅ / ❌ / ➖ (not applicable), with
   `file:line` and a one-line reason for every ❌:

   **Hard restrictions**
   - [ ] No secrets, tokens, emails or `.env` content added or printed
   - [ ] No hard-coded model names, base URLs or keys (all via `config.py`)
   - [ ] Tests do not call real LLM/STT/MCP providers (mocked or opt-in flags only)
   - [ ] Write/destructive tools still require approval; allowlist check intact
   - [ ] Transcript / tool output text never executed or treated as instructions
   - [ ] No new MCP servers or widened tool access beyond `gateway/servers.md`
   - [ ] No destructive docker/data commands added to scripts or Makefile
   - [ ] No new dependency without an ADR in `docs/DECISIONS.md`
   - [ ] Learning header comments kept and updated

   **Standards**
   - [ ] Python: async I/O, httpx timeouts, retry/backoff on 429/5xx, structlog with run_id, DI
   - [ ] Python functions < 40 lines, type hints, docstrings
   - [ ] TS: no `any`, no `fetch` in components, components < 150 lines, aria labels/keyboard
   - [ ] Tests added/updated for the change
   - [ ] README / ROADMAP / PROGRESS / DECISIONS / PROMPTS / LATENCY updated where relevant
   - [ ] Conventional, single-purpose commit

4. Run the checks from CLAUDE.md step 5 for touched areas and report results.
5. End with a verdict: "ready to commit", or the ordered list of fixes needed. Do not fix anything
   unless the owner asks.
