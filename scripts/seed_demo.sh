#!/usr/bin/env bash
# =====================================================================================
# scripts/seed_demo.sh
# PURPOSE: create demo data so the app is fun to try immediately: a few notes in notes-mcp and
#   one saved workflow (optionally scheduled) in the backend.
# MILESTONE: M10 (needs M4 notes-mcp, M8 saved workflows). Status: SCAFFOLD.
# LEARN FIRST: calling the API with curl, idempotent seed scripts (ROADMAP M10).
#
# CONTENTS TO IMPLEMENT:
#   1. set -euo pipefail; API=${API_BASE_URL:-http://localhost:8000}
#   2. wait for $API/api/health/ready (retry up to 30 s)
#   3. notes: create 3-4 demo notes by planning+running a seed workflow through the API, OR via
#      a small `uv run python -m notes_mcp.seed` helper (decide in M10) — demo content only
#      (groceries, dentist, release notes), no personal data
#   4. workflow: POST /api/workflows/plan is an LLM call — instead PUT a fixed workflow JSON from
#      a here-doc so seeding is free and deterministic; then POST .../save
#   5. idempotent: skip items whose titles already exist
#
# EDGE CASES & SAFETY: never deletes anything; refuses to run if API points to a non-localhost
#   host unless --force is given; no secrets needed.
# TESTS: manual; README "Using the app" references it once verified.
# REFERENCES: curl man page (--fail, --retry); jq manual.
# =====================================================================================
set -euo pipefail

echo "TBD - milestone M10: scripts/seed_demo.sh is a scaffold stub (see header)." >&2
exit 1
