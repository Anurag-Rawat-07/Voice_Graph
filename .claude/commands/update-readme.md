---
description: Reconcile README.md with the Makefile, docker-compose.yml, scripts and .env.example
---

# /update-readme

Goal: every command in `README.md` is real, verified, or explicitly marked "(untested)".

1. Read `README.md`, `Makefile`, `docker-compose.yml`, `scripts/*.sh`, `.env.example`,
   `frontend/SETUP.md` and `docs/ROADMAP.md`. Do **not** read `.env`.
2. Build three lists and show them:
   - commands/targets/env vars/ports/services present in the source files but missing from README;
   - things in README that no longer exist in the source files;
   - things whose description differs (ports, flags, defaults).
3. Classify every command as **safe** (read-only or local: `make lint`, `make test`, `uv sync`,
   `uv run pytest`, `npm run test`, `npm run build`, `docker compose ps`, `docker compose config`)
   or **unsafe/expensive** (anything that pushes, deletes volumes, calls paid APIs, or needs real
   secrets). Ask before running anything not on the safe list.
4. Run each safe command. Record pass/fail and copy short error output for failures.
5. Edit README:
   - keep the section order required by CLAUDE.md;
   - Commands table: only commands that work now, each verified or marked "(untested)";
   - Configuration table: one row per variable in `.env.example` (name, purpose, default/example,
     required?) — never real values;
   - Project status: mirror the milestone checkboxes from `docs/ROADMAP.md`.
6. Show the diff, then commit as `docs: sync README with commands` (do not push).
