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


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """API tests with fakes (no network, fake services from conftest)."""
#
# import json
#
# from fastapi.testclient import TestClient
#
# from app.api import Services
# from app.workflow.models import Workflow
# from tests.conftest import FakeLLM, make_step
#
# WEBM = b"\x1a\x45\xdf\xa3" + b"\x00" * 60
#
#
# def saved_workflow(services: Services, *steps: object) -> Workflow:
#     wf = Workflow(title="t", steps=list(steps) or [make_step("a")])
#     services.workflows.save(wf)
#     return wf
#
#
# def test_health_ok(app_client: TestClient) -> None:
#     response = app_client.get("/api/health")
#     assert response.status_code == 200 and response.json()["status"] == "ok"
#     assert "X-Request-ID" in response.headers
#
#
# def test_ready_and_tools(app_client: TestClient) -> None:
#     assert app_client.get("/api/health/ready").json()["status"] == "ready"
#     tools = {t["name"]: t["risk"] for t in app_client.get("/api/tools").json()}
#     assert tools["delete_note"] == "destructive" and "drop_database" not in tools
#
#
# def test_transcribe_happy_path(app_client: TestClient) -> None:
#     files = {"file": ("speech.webm", WEBM, "audio/webm;codecs=opus")}
#     assert app_client.post("/api/transcribe", files=files).json()["text"]
#
#
# def test_transcribe_rejects_oversized_audio(app_client: TestClient, services: Services) -> None:
#     big = WEBM + b"\x00" * services.settings.max_audio_bytes
#     response = app_client.post("/api/transcribe", files={"file": ("a.webm", big, "audio/webm")})
#     assert response.status_code == 413
#     assert services.transcriber.calls == 0
#
#
# def test_plan_returns_workflow_graph(app_client: TestClient, fake_llm: FakeLLM) -> None:
#     step = {"id": "a", "name": "List", "server": "notes", "tool": "list_notes"}
#     fake_llm.responses = [json.dumps({"title": "List notes", "steps": [step]})]
#     response = app_client.post("/api/workflows/plan", json={"transcript": "list my notes"})
#     assert response.status_code == 201 and response.json()["steps"][0]["id"] == "a"
#
#
# def test_plan_with_invalid_llm_output_returns_422(
#     app_client: TestClient, fake_llm: FakeLLM
# ) -> None:
#     fake_llm.responses = ["bad"] * 3
#     response = app_client.post("/api/workflows/plan", json={"transcript": "x"})
#     assert response.status_code == 422 and response.json()["raw_excerpt"] == "bad"
#
#
# def test_update_cannot_downgrade_risk(app_client: TestClient, services: Services) -> None:
#     wf = saved_workflow(services, make_step("d", tool="delete_note", arguments={"note_id": 1}))
#     body = wf.model_dump(mode="json")
#     body["steps"][0].update(requires_approval=False, risk="read")
#     stored = app_client.put(f"/api/workflows/{wf.id}", json=body).json()
#     assert stored["steps"][0]["requires_approval"] is True
#     assert stored["steps"][0]["risk"] == "destructive"
#
#
# def test_run_streams_replayed_then_live_events(
#     app_client: TestClient, services: Services
# ) -> None:
#     wf = saved_workflow(services, make_step("a"), make_step("b", ["a"]))
#     run_id = app_client.post(f"/api/workflows/{wf.id}/run").json()["run_id"]
#     with app_client.websocket_connect(f"/ws/runs/{run_id}") as ws:
#         received = []
#         while not received or received[-1]["type"] != "run_finished":
#             message = ws.receive_json()
#             if message["type"] != "ping":
#                 received.append(message)
#     seqs = [m["seq"] for m in received]
#     assert seqs == sorted(seqs) and received[0]["type"] == "run_started"
#     assert received[-1]["payload"]["status"] == "succeeded"
#
#
# def test_unknown_run_websocket_closes_4404(app_client: TestClient) -> None:
#     with app_client.websocket_connect("/ws/runs/nope") as ws:
#         message = ws.receive()
#     assert message["code"] == 4404
#
#
# def test_approve_non_waiting_step_returns_409(app_client: TestClient) -> None:
#     response = app_client.post("/api/runs/r1/steps/a/approve", json={"approved": True})
#     assert response.status_code == 409
#
#
# def test_explain_returns_debugger_output_without_applying_it(
#     app_client: TestClient, services: Services, fake_llm: FakeLLM
# ) -> None:
#     from app.mcp.gateway_client import GatewayError
#     from tests.conftest import fail_then_succeed
#
#     services.gateway.handlers["list_notes"] = fail_then_succeed(99)
#     wf = saved_workflow(services, make_step("a", arguments={"limit": 5}))
#     run_id = app_client.post(f"/api/workflows/{wf.id}/run").json()["run_id"]
#     with app_client.websocket_connect(f"/ws/runs/{run_id}") as ws:
#         while ws.receive_json()["type"] != "run_finished":
#             pass
#     fake_llm.responses = [
#         json.dumps({"summary": "s", "likely_cause": "c", "suggested_arguments": {"limit": 1}})
#     ]
#     response = app_client.post(f"/api/runs/{run_id}/steps/a/explain")
#     assert response.status_code == 200 and response.json()["suggested_arguments"] == {"limit": 1}
#     assert services.workflows.get(wf.id).steps[0].arguments == {"limit": 5}
#     assert GatewayError  # imported for readers: the fake raises this transient error
