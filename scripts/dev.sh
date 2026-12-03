#!/usr/bin/env bash
# =====================================================================================
# scripts/dev.sh
# PURPOSE: start the backend (uvicorn --reload) and the frontend (vite) for local development
#   without Docker, with prefixed logs, and stop both on Ctrl+C. Used by `make dev`.
# MILESTONE: M1. Status: SCAFFOLD — prints a message and exits.
# LEARN FIRST: bash job control, `trap` for cleanup, `set -euo pipefail` (ROADMAP M1).
#
# CONTENTS TO IMPLEMENT:
#   1. set -euo pipefail; cd to the repo root (dirname of this script / ..)
#   2. check prerequisites: uv, node/npm present; .env exists (do NOT print it); warn if the
#      gateway is not reachable (optional, M4)
#   3. (cd backend && uv run uvicorn app.main:create_app --factory --reload --port 8000) &
#   4. (cd frontend && npm run dev -- --port 5173) &
#   5. trap 'kill 0' INT TERM EXIT  — stop both children on exit
#   6. wait
#
# EDGE CASES & SAFETY: never echo env values; never delete data; fail fast with a clear message
#   if frontend/package.json does not exist yet (run frontend/SETUP.md first).
# TESTS: manual (`make dev`), documented in README once verified.
# REFERENCES: Bash manual "Job Control", "trap"; uvicorn docs "Settings (--reload, --factory)".
# =====================================================================================
set -euo pipefail

echo "TBD - milestone M1: scripts/dev.sh is a scaffold stub (see header)." >&2
exit 1

# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: apply these changes when you reach the milestone in the header above.
# (untested) - check it against the current docs when you get to this milestone.
# =====================================================================================
# #!/usr/bin/env bash
# set -euo pipefail                       # stop on errors, unset vars and failed pipes
# cd "$(dirname "$0")/.."                 # always run from the repo root
#
# need() { command -v "$1" >/dev/null || { echo "missing prerequisite: $1" >&2; exit 1; }; }
# need uv
# need npm
# [[ -f .env ]] || { echo "no .env: copy .env.example to .env and fill it in" >&2; exit 1; }
# [[ -f frontend/package.json ]] || { echo "run frontend/SETUP.md first" >&2; exit 1; }
#
# # `kill 0` sends the signal to every process in this script's process group, so Ctrl+C
# # (or any exit) stops BOTH servers - no orphan uvicorn left behind.
# trap 'kill 0' INT TERM EXIT
#
# # The backend reads ../.env? No: pydantic-settings reads `.env` from the CURRENT folder,
# # so we export the root .env into the environment first (values are never printed).
# set -a; source .env; set +a
#
# (cd backend && uv run uvicorn app.main:create_app --factory --reload --port 8000 2>&1 | sed 's/^/[backend] /') &
# (cd frontend && npm run dev -- --port 5173 2>&1 | sed 's/^/[frontend] /') &
# wait
