# =====================================================================================
# backend/tests/integration/test_api.py
# PURPOSE: end-to-end HTTP/WebSocket tests of the FastAPI app with every external dependency
#   replaced by fakes (transcriber, LLM, gateway, in-memory SQLite).
# MILESTONE: M1 (health) and every API milestone after; completed in M9.
# LEARN FIRST: FastAPI TestClient, dependency_overrides, websocket_connect (ROADMAP M9).
# CONTENTS TO IMPLEMENT: the tests below using the app_client fixture from conftest.
# EDGE CASES & SAFETY: no network; the app is created per test with fake settings.
# REFERENCES: FastAPI docs "Testing", "Testing WebSockets", "Testing Dependencies with Overrides".
# =====================================================================================
"""API tests with fakes."""

import pytest

from app.main import create_app  # noqa: F401  (used once implemented)

pytestmark = pytest.mark.skip(reason="TODO(M1+): implement app.main and routes")


def test_health_ok() -> None:
    """GET /api/health -> 200 {'status': 'ok'}."""


def test_transcribe_rejects_oversized_audio() -> None:
    """POST /api/transcribe with > MAX_AUDIO_MB -> 413; FakeTranscriber not called."""


def test_plan_returns_workflow_graph() -> None:
    """POST /api/workflows/plan with FakeLLM -> 201 and a Workflow with steps."""


def test_update_cannot_downgrade_risk() -> None:
    """PUT a workflow with requires_approval=False on delete_note -> stored as True."""


def test_run_streams_replayed_then_live_events() -> None:
    """POST /run then websocket_connect('/ws/runs/{id}') receives ordered events."""


def test_approve_non_waiting_step_returns_409() -> None:
    """POST .../approve for a step not awaiting approval -> 409."""


def test_explain_returns_debugger_output_without_applying_it() -> None:
    """POST .../explain -> DebugExplanation; step arguments unchanged."""
