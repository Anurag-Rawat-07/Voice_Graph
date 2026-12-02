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
