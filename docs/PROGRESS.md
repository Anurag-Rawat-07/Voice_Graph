# Progress log

One entry per working session, newest at the bottom. Agents read the **last entry** before
starting work (CLAUDE.md, workflow step 1).

Template:

```
## YYYY-MM-DD — Mx short title
- Done:
- Checks: (ruff / mypy / pytest / npm results)
- Problems & how they were solved:
- Next:
- What I learned:
```

---

## 2026-12-03 — M0 Scaffold

- Done: created the full folder structure; every file has a learning header (PURPOSE, MILESTONE,
  LEARN FIRST, CONTENTS TO IMPLEMENT, EDGE CASES & SAFETY, TESTS, REFERENCES). Python modules have
  typed stubs raising `NotImplementedError("Milestone Mx")`; TypeScript files have typed stubs with
  `// TODO(Mx)`. Wrote CLAUDE.md, AGENTS.md, folder CLAUDE.md files, `.claude/` settings + commands,
  all docs, Compose/Makefile/CI skeletons.
- Checks: `make setup`, `make lint` (ruff + format + mypy --strict) and `make test` pass.
  Backend: 62 tests collected, all skipped. notes-mcp: 6 collected, all skipped. YAML/JSON files
  parse. `docker compose config` needs a `.env` (not yet created), so it is untested.
- Problems & how they were solved:
  - `.env.example` could NOT be written by the agent: the `Edit(./.env.*)` deny rule in
    `.claude/settings.json` also matches `.env.example`. The draft content was handed to the
    owner to copy into place. See `.claude/README.md` for the trade-off.
  - Ruff treated `app` as third-party → fixed `src = ["."]`.
  - A repository method named `list` would shadow `list[...]` in annotations → renamed to
    `list_workflows`.
  - PyYAML is needed to read the YAML configs, but it was not in the approved dependency list.
    It was NOT added; decide in M3/M4 with an ADR.
- Next: M1 — run `frontend/SETUP.md`, implement `config.py`, `logging.py`, `main.py`, health route,
  Dockerfiles and compose for backend + frontend.
- What I learned: (owner to fill in)

## 2026-12-03 — Reference implementation for M1–M10 (commented) + SRS

- Done: wrote a complete reference implementation for every milestone and embedded it as a
  commented-out `REFERENCE IMPLEMENTATION` block at the bottom of each file (82 files: backend
  app + tests, notes-mcp, frontend src + tests, Makefile, scripts, compose, Dockerfiles, e2e CI,
  pyproject notes). Stubs and learning headers are unchanged, so nothing new runs yet. Added
  `SRS.md` (requirements, interfaces, data model, folder structure, file-by-file walkthrough,
  setup/commands). New comment-only files: `backend/tests/unit/test_repositories.py`,
  `test_scheduler.py`, `test_debugger.py`, `frontend/tests/unit/fixtures.ts`. Reference config
  files (vite/vitest setup/playwright) added to `frontend/SETUP.md` section 8.
- Checks: on the repo, `make lint` passes and `make test` gives 62 + 6 skipped (unchanged). The
  reference code itself was verified in a scratch copy: backend ruff + mypy --strict clean,
  pytest 75 passed / 17 opt-in skipped; notes-mcp 8 passed; frontend tsc strict clean, Vitest
  38 passed; uvicorn smoke test (health 200, ready 503 degraded without gateway). Not run:
  Docker, real gateway, real Groq/LLM, Playwright.
- Problems & how they were solved: ruff reads `# noqa` even inside comments, so markers in the
  blocks are written as `# [noqa: X]` (add back when uncommenting). Testing Library needs
  `afterEach(cleanup)` when Vitest `globals: false`; jsdom needs a `<dialog>` polyfill.
  An executor bug surfaced by tests (an unexpected exception in one step aborted the run) was
  fixed with a per-step crash guard.
- Open decisions: PyYAML (+ types-PyYAML) needs an ADR before the YAML-reading code is used;
  gateway flags/registration of notes-mcp must be verified (see SRS section 11). ROADMAP boxes
  stay unticked. Nothing committed (owner asked not to commit).
- Next: M1 — implement config.py, logging.py, main.py, routes_health.py using the reference
  blocks; run frontend/SETUP.md.
- What I learned: (owner to fill in)

