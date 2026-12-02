# `.claude/` — how Claude Code is configured for this repo

PURPOSE: explain every permission rule in `settings.json` (JSON cannot hold comments) and list the
project slash commands in `commands/`.

## How permissions work (short version)

- `allow` rules let Claude run a matching tool call **without asking you**.
- `deny` rules **block** a matching tool call even if you would otherwise approve it.
- Anything matching neither list still works, but Claude must ask you first.
- `Bash(prefix:*)` matches any command starting with `prefix`; `Bash(cmd)` matches exactly `cmd`.
- `Read(./path)` / `Edit(./path)` match file paths relative to the repo root.
- Deny wins over allow. Personal overrides go in `.claude/settings.local.json` (git-ignored).

Reference: Claude Code documentation — "Settings" and "Identity and Access Management / permissions".

## Allow rules (safe, frequent, read-mostly or sandboxed)

| Rule | Why it is allowed |
|------|-------------------|
| `Bash(uv run:*)` | Runs project tools (pytest, ruff, mypy) inside the project's virtualenv. Needed on every task. |
| `Bash(uv sync)` | Installs exactly what `pyproject.toml`/`uv.lock` say. Exact match only: `uv sync --upgrade` still asks. |
| `Bash(npm run:*)` | Runs scripts defined in `frontend/package.json` (lint, test, build, dev). Note: `npm install <pkg>` is **not** allowed — adding deps needs your approval + an ADR. |
| `Bash(make lint)` | Runs all linters via the Makefile. |
| `Bash(make test)` | Runs all unit tests (mocked providers only). |
| `Bash(docker compose ps)` | Read-only: shows container status. |
| `Bash(docker compose logs:*)` | Read-only: shows container logs for debugging. |

## Deny rules (dangerous or secret-exposing)

| Rule | Why it is denied |
|------|------------------|
| `Bash(git push:*)` | The owner decides what leaves the machine. Claude commits locally only. |
| `Bash(rm -rf:*)` | Recursive force delete can destroy work or data with one typo. |
| `Bash(docker system prune:*)` | Deletes images, containers, networks — and with `--volumes`, data. |
| `Bash(docker volume rm:*)` | Volumes hold the SQLite DB and notes; deleting them loses user data. |
| `Read(./.env)`, `Read(./.env.*)` | `.env` holds real API keys. Claude must never see or print them. Note `.env.example` also matches `./.env.*`: Claude edits `.env.example` with Edit/Write, and you can paste it in if Claude needs to see it. |
| `Read(./backend/.env)`, `Read(./backend/.env.*)` | Same protection if a `.env` is placed next to the backend. |
| `Edit(./.env)`, `Edit(./.env.*)` | Claude must not write secrets files either. **Caveat:** `./.env.*` also matches `.env.example`, so Claude cannot write that file itself — it drafts the change and you apply it. Remove `Edit(./.env.*)` (keep `Edit(./.env)`) if you want Claude to maintain `.env.example` directly. |

Deny rules are a safety net, not a sandbox: `cat .env` through Bash is a separate path. The
CLAUDE.md rule "never read .env" still applies to every tool.

## Slash commands (`commands/`)

| Command | What it does |
|---------|--------------|
| `/next-milestone` | Finds the first unchecked milestone in `docs/ROADMAP.md`, teaches its concepts, proposes a plan, waits for "go", implements, updates docs + README. |
| `/update-readme` | Reconciles README with Makefile, compose, scripts, `.env.example`; runs safe commands; marks the rest "(untested)". |
| `/review` | Reviews `git diff` against every CLAUDE.md restriction and standard; outputs a checklist. |
| `/explain <file>` | Explains a file like a teacher, then asks you 3 quiz questions. |
