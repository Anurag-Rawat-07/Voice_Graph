# =====================================================================================
# backend/app/api/routes_runs.py
# PURPOSE: start and control workflow runs: run, cancel, approve/reject a step, retry a step,
#   and ask the debugger LLM to explain a failed step.
# MILESTONE: M5 (run, cancel, approve), M7 (explain, retry).
# LEARN FIRST: background tasks vs asyncio tasks, 202 Accepted, idempotent actions
#   (ROADMAP M5, M7).
#
# CONTENTS TO IMPLEMENT:
#   POST /api/workflows/{workflow_id}/run       -> RunCreated {run_id} (202)
#       creates Run(status=pending), starts executor.run(...) as an asyncio task kept in a
#       registry on app.state (so it can be cancelled), returns immediately. The client then
#       opens WS /ws/runs/{run_id}.
#   GET  /api/runs/{run_id}                     -> RunDetail {run, step_runs[]}
#   POST /api/runs/{run_id}/cancel              -> 202; executor.cancel(run_id); idempotent
#   POST /api/runs/{run_id}/steps/{step_id}/approve   body ApprovalRequest {approved: bool,
#       note?: str} -> 204; approvals.decide(...); 409 if the step is not awaiting_approval
#   POST /api/runs/{run_id}/steps/{step_id}/retry     body RetryRequest {arguments?: dict}
#       -> 202; only for failed steps; edited arguments are re-validated against the tool's
#       input schema; destructive/write steps go through approval again.
#   POST /api/runs/{run_id}/steps/{step_id}/explain   -> DebugExplanation
#       debugger.explain(step, step_run); NEVER applies the suggested fix.
#
# EDGE CASES & SAFETY: approving requires the step to exist in that run and be awaiting approval
#   (no approving future steps in advance); retry/explain only on failed steps (409 otherwise);
#   concurrent run limit per workflow (1) to keep SQLite happy.
# TESTS: test_api.py — run returns 202 + run_id; approve on a non-waiting step -> 409;
#   explain returns the fake debugger's output; test_approvals.py for the gate itself.
# REFERENCES: FastAPI docs "Background Tasks" (and why we use asyncio tasks instead), "Status
#   Codes"; Python docs "asyncio - Tasks".
# =====================================================================================
"""Run control endpoints."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from app.llm.debugger import DebugExplanation

router = APIRouter(prefix="/api", tags=["runs"])


class RunCreated(BaseModel):
    """TODO(M5): run_id: str."""


class RunDetail(BaseModel):
    """TODO(M5): run: Run, step_runs: list[StepRun]."""


class ApprovalRequest(BaseModel):
    """TODO(M5): approved: bool, note: str | None."""


class RetryRequest(BaseModel):
    """TODO(M7): arguments: dict[str, Any] | None (edited inputs)."""


@router.post("/workflows/{workflow_id}/run", status_code=202)
async def start_run(workflow_id: str) -> RunCreated:
    """Start executing a workflow; progress streams over WebSocket."""
    raise NotImplementedError("Milestone M5")


@router.get("/runs/{run_id}")
async def get_run(run_id: str) -> RunDetail:
    """Return a run and all its step runs."""
    raise NotImplementedError("Milestone M5")


@router.post("/runs/{run_id}/cancel", status_code=202)
async def cancel_run(run_id: str) -> None:
    """Cancel a running workflow (idempotent)."""
    raise NotImplementedError("Milestone M5")


@router.post("/runs/{run_id}/steps/{step_id}/approve", status_code=204)
async def approve_step(run_id: str, step_id: str, body: ApprovalRequest) -> None:
    """Approve or reject a step that is awaiting approval."""
    raise NotImplementedError("Milestone M5")


@router.post("/runs/{run_id}/steps/{step_id}/retry", status_code=202)
async def retry_step(run_id: str, step_id: str, body: RetryRequest) -> None:
    """Retry one failed step, optionally with edited arguments."""
    raise NotImplementedError("Milestone M7")


@router.post("/runs/{run_id}/steps/{step_id}/explain")
async def explain_step(run_id: str, step_id: str) -> DebugExplanation:
    """Ask the debugger LLM why a step failed (suggestion only, never applied)."""
    raise NotImplementedError("Milestone M7")
