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


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Workflow planning and management endpoints."""
#
# from __future__ import annotations
#
# import asyncio
# from datetime import datetime
#
# from fastapi import APIRouter, HTTPException
# from pydantic import BaseModel, Field
#
# from app.api import Services, ServicesDep
# from app.workflow.graph import validate_graph
# from app.workflow.models import Workflow, WorkflowRecord
#
# router = APIRouter(prefix="/api/workflows", tags=["workflows"])
#
#
# class PlanRequest(BaseModel):
#     """Body of POST /plan. The length limit from settings is checked in the route."""
#
#     transcript: str = Field(min_length=1)
#
#
# class WorkflowSummary(BaseModel):
#     """One row of the workflow library."""
#
#     id: str
#     title: str
#     created_at: datetime
#     saved: bool
#     schedule: str | None
#
#
# class ScheduleRequest(BaseModel):
#     """5-field cron expression; None removes the schedule."""
#
#     cron: str | None = None
#
#
# def _summary(rec: WorkflowRecord) -> WorkflowSummary:
#     """Database row -> API summary."""
#     return WorkflowSummary(
#         id=rec.id,
#         title=rec.title,
#         created_at=rec.created_at,
#         saved=rec.saved,
#         schedule=rec.schedule,
#     )
#
#
# async def _load(services: Services, workflow_id: str) -> Workflow:
#     """Load a workflow or raise 404."""
#     workflow = await asyncio.to_thread(services.workflows.get, workflow_id)
#     if workflow is None:
#         raise HTTPException(404, f"workflow {workflow_id} not found")
#     return workflow
#
#
# # plan: transcript -> planner (LLM) -> validated Workflow -> saved -> returned.
# # PlannerError / GraphValidationError become 422 via the handlers in main.py.
# @router.post("/plan", status_code=201)
# async def plan_workflow(body: PlanRequest, services: ServicesDep) -> Workflow:
#     """Turn a transcript into a validated workflow graph."""
#     limit = services.settings.max_transcript_chars
#     if len(body.transcript) > limit:
#         raise HTTPException(422, f"transcript is longer than {limit} characters")
#     tools = await services.registry.list_allowed()
#     workflow = await services.planner.plan(body.transcript.strip(), tools)
#     await asyncio.to_thread(services.workflows.save, workflow)
#     return workflow
#
#
# @router.get("/{workflow_id}")
# async def get_workflow(workflow_id: str, services: ServicesDep) -> Workflow:
#     """Return one workflow or 404."""
#     return await _load(services, workflow_id)
#
#
# # update: the client may edit names/arguments/dependencies, but the SERVER decides risk
# # and approval: every step is re-checked against the allowlist and recomputed here.
# @router.put("/{workflow_id}")
# async def update_workflow(workflow_id: str, body: Workflow, services: ServicesDep) -> Workflow:
#     """Replace a workflow with the user's edited version (fully re-validated)."""
#     existing = await _load(services, workflow_id)
#     edited = body.model_copy(
#         update={
#             "id": existing.id,
#             "created_at": existing.created_at,
#             "transcript": existing.transcript,
#         }
#     )
#     await services.registry.list_allowed()  # make sure the tool cache is fresh
#     for step in edited.steps:
#         tool = services.registry.get(step.server, step.tool)  # 403 if not allowlisted
#         step.risk = tool.risk
#         step.requires_approval = services.registry.effective_requires_approval(step)
#     validate_graph(edited, services.settings.max_steps)
#     await asyncio.to_thread(services.workflows.save, edited)
#     return edited
#
#
# @router.get("")
# async def list_workflows(services: ServicesDep, saved: bool = False) -> list[WorkflowSummary]:
#     """List workflows, optionally only saved ones."""
#     records = await asyncio.to_thread(services.workflows.list_records, saved)
#     return [_summary(r) for r in records]
#
#
# async def _summary_of(services: Services, workflow_id: str) -> WorkflowSummary:
#     """Re-read the row after a change and summarise it."""
#     rec = await asyncio.to_thread(services.workflows.get_record, workflow_id)
#     if rec is None:
#         raise HTTPException(404, f"workflow {workflow_id} not found")
#     return _summary(rec)
#
#
# @router.post("/{workflow_id}/save")
# async def save_workflow(workflow_id: str, services: ServicesDep) -> WorkflowSummary:
#     """Mark a workflow as saved in the library."""
#     await _load(services, workflow_id)
#     await asyncio.to_thread(services.workflows.set_saved, workflow_id, True)
#     return await _summary_of(services, workflow_id)
#
#
# # schedule: validate + register with APScheduler FIRST (ValueError -> 422), and only
# # then store the cron in the DB, so the DB never holds an invalid schedule.
# @router.post("/{workflow_id}/schedule")
# async def schedule_workflow(
#     workflow_id: str, body: ScheduleRequest, services: ServicesDep
# ) -> WorkflowSummary:
#     """Set or clear a cron schedule for a saved workflow."""
#     await _load(services, workflow_id)
#     if services.scheduler is None:
#         raise HTTPException(503, "scheduler is not running")
#     if body.cron:
#         try:
#             services.scheduler.schedule(workflow_id, body.cron)
#         except ValueError as exc:
#             raise HTTPException(422, f"invalid cron expression: {exc}") from exc
#         await asyncio.to_thread(services.workflows.set_saved, workflow_id, True)
#     else:
#         services.scheduler.unschedule(workflow_id)
#     await asyncio.to_thread(services.workflows.set_schedule, workflow_id, body.cron or None)
#     return await _summary_of(services, workflow_id)
