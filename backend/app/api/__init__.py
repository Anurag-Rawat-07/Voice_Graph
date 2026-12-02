# =====================================================================================
# PURPOSE: HTTP + WebSocket layer. Routes here are THIN: parse/validate input, call a service,
#   map service errors to HTTP errors. No business logic, no direct DB or provider calls.
# MILESTONE: M1 (health) and M2-M8 (one router per feature).
# LEARN FIRST: FastAPI APIRouter, Depends, response_model (ROADMAP M1).
# CONTENTS TO IMPLEMENT: optionally a `deps.py`-style set of dependency getters here
#   (get_planner, get_executor, get_repo, ...) reading services from request.app.state.
# EDGE CASES & SAFETY: every route validates sizes/limits from Settings before calling services.
# TESTS: tests/integration/test_api.py.
# REFERENCES: FastAPI docs "Bigger Applications - Multiple Files", "Dependencies".
# =====================================================================================
"""HTTP and WebSocket routers."""
