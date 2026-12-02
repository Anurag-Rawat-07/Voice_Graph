# =====================================================================================
# backend/app/api/routes_workflows.py
# PURPOSE: create (plan), read, edit, list, save and schedule workflows.
# MILESTONE: M3 (plan, get), M6 (update), M8 (list, save, schedule).
# LEARN FIRST: REST resource design, PUT vs PATCH, idempotency, validation errors (ROADMAP M3).
#
# CONTENTS TO IMPLEMENT:
#   POST /api/workflows/plan            body PlanRequest {transcript: str}
#       -> Workflow (status 201). Steps: enforce max_transcript_chars; tools =
#       registry.list_allowed(); workflow = await planner.plan(transcript, tools);
#       graph.validate_graph(workflow, registry, settings.max_steps); repo.save_workflow(...)
#       Errors: PlannerError -> 422 {detail, raw_excerpt?}; LLM 429 -> 429; timeout -> 504.
#   GET  /api/workflows/{workflow_id}   -> Workflow | 404
#   PUT  /api/workflows/{workflow_id}   body Workflow (user edits from the graph UI)
#       -> Workflow. Re-run full validation (allowlist, DAG, limits). Risk and
#       requires_approval are RECOMPUTED from the allowlist — client values are not trusted.
#   GET  /api/workflows?saved=true      -> list[WorkflowSummary] {id, title, created_at,
#       saved, schedule}
#   POST /api/workflows/{workflow_id}/save  -> WorkflowSummary (marks it saved, optional title)
#   POST /api/workflows/{workflow_id}/schedule  body ScheduleRequest {cron: str | None}
#       -> WorkflowSummary. None removes the schedule. Validates cron; scheduler.schedule(...)
#   (POST /api/workflows/{id}/run lives in routes_runs.py.)
#
# EDGE CASES & SAFETY: the transcript is data, never instructions; workflow ids are server
#   generated (uuid4); reject steps referencing unknown tools (403/422); max 15 steps.
# TESTS: test_api.py — plan happy path (fake planner), plan with invalid LLM output -> 422,
#   PUT that sets requires_approval=false on a destructive tool still stores true.
# REFERENCES: FastAPI docs "Body - Multiple Parameters", "Handling Errors"; APScheduler docs
#   "CronTrigger".
# =====================================================================================
"""Workflow planning and management endpoints."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from app.workflow.models import Workflow

router = APIRouter(prefix="/api/workflows", tags=["workflows"])


class PlanRequest(BaseModel):
    """TODO(M3): transcript: str (min 1, max settings.max_transcript_chars)."""


class WorkflowSummary(BaseModel):
    """TODO(M8): id, title, created_at, saved: bool, schedule: str | None."""


class ScheduleRequest(BaseModel):
    """TODO(M8): cron: str | None (5-field cron expression; None = unschedule)."""


@router.post("/plan", status_code=201)
async def plan_workflow(body: PlanRequest) -> Workflow:
    """Turn a transcript into a validated workflow graph."""
    raise NotImplementedError("Milestone M3")


@router.get("/{workflow_id}")
async def get_workflow(workflow_id: str) -> Workflow:
    """Return one workflow or 404."""
    raise NotImplementedError("Milestone M3")


@router.put("/{workflow_id}")
async def update_workflow(workflow_id: str, body: Workflow) -> Workflow:
    """Replace a workflow with the user's edited version (fully re-validated)."""
    raise NotImplementedError("Milestone M6")


@router.get("")
async def list_workflows(saved: bool = False) -> list[WorkflowSummary]:
    """List workflows, optionally only saved ones."""
    raise NotImplementedError("Milestone M8")


@router.post("/{workflow_id}/save")
async def save_workflow(workflow_id: str) -> WorkflowSummary:
    """Mark a workflow as saved in the library."""
    raise NotImplementedError("Milestone M8")


@router.post("/{workflow_id}/schedule")
async def schedule_workflow(workflow_id: str, body: ScheduleRequest) -> WorkflowSummary:
    """Set or clear a cron schedule for a saved workflow."""
    raise NotImplementedError("Milestone M8")
