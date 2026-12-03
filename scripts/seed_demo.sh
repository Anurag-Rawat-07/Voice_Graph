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

# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: apply these changes when you reach the milestone in the header above.
# (untested) - check it against the current docs when you get to this milestone.
# =====================================================================================
# #!/usr/bin/env bash
# # Seeds demo data through the PUBLIC API only (never touches database files).
# set -euo pipefail
# API="${API_BASE_URL:-http://localhost:8000}"
#
# # Safety: refuse to seed a non-local backend unless --force is given.
# if [[ ! "$API" =~ ^http://(localhost|127\.0\.0\.1) && "${1:-}" != "--force" ]]; then
#   echo "refusing to seed $API (not localhost); pass --force if you really mean it" >&2
#   exit 1
# fi
#
# # 1. wait up to 30 s for readiness (DB + gateway)
# for _ in $(seq 30); do
#   curl -sf "$API/api/health/ready" >/dev/null && break
#   sleep 1
# done
#
# # 2. skip if the demo workflow already exists (idempotent)
# if curl -sf "$API/api/workflows?saved=true" | grep -q '"Demo: morning notes"'; then
#   echo "demo data already present"; exit 0
# fi
#
# # 3. create the demo workflow. /plan costs ONE free-tier LLM call; the transcript is
# #    fixed and harmless. Running it creates the notes (after you approve create_note).
# WF=$(curl -sf -H 'content-type: application/json' \
#   -d '{"transcript":"create three notes: groceries (milk, eggs), dentist (tuesday 9am), release notes (v1 shipped)"}' \
#   "$API/api/workflows/plan")
# ID=$(printf '%s' "$WF" | python3 -c 'import json,sys; print(json.load(sys.stdin)["id"])')
# curl -sf -X POST "$API/api/workflows/$ID/save" >/dev/null
# echo "saved demo workflow $ID - run it from the UI and approve the create_note steps"
