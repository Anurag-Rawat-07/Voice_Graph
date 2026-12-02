# =====================================================================================
# backend/app/db/repositories.py
# PURPOSE: all database reads/writes for workflows, runs, step runs and events, behind small
#   classes so services never write SQL and tests can swap in-memory fakes.
# MILESTONE: M5 (runs, step runs, events, workflows), M8 (saved/scheduled queries).
# LEARN FIRST: repository pattern, transactions, SQLModel select(), JSON columns,
#   asyncio.to_thread for sync DB work (ROADMAP M5).
#
# CONTENTS TO IMPLEMENT (each method opens a short Session; async wrappers call to_thread):
#   class WorkflowRepository(engine):
#     save(workflow: Workflow) -> None                (upsert WorkflowRecord)
#     get(workflow_id: str) -> Workflow | None
#     list_workflows(saved_only: bool = False, limit: int = 50) -> list[Workflow]
#     set_saved(workflow_id: str, saved: bool) -> None
#     set_schedule(workflow_id: str, cron: str | None) -> None
#     list_scheduled() -> list[tuple[str, str]]       (workflow_id, cron)
#   class RunRepository(engine):
#     create_run(workflow_id: str, trigger: str) -> Run
#     set_run_status(run_id: str, status: RunStatus) -> None   (sets finished_at if terminal)
#     get_run(run_id: str) -> Run | None
#     upsert_step_run(step_run: StepRun) -> None
#     list_step_runs(run_id: str) -> list[StepRun]
#     latest_step_run(run_id: str, step_id: str) -> StepRun | None
#   class EventRepository(engine):
#     append(run_id, type, payload, step_id) -> Event  (returns with seq assigned)
#     list_after(run_id: str, after_seq: int) -> list[Event]  (ORDER BY seq)
#
# EDGE CASES & SAFETY: parameterised queries only (SQLModel does this — never f-string SQL);
#   truncate oversized JSON before insert; no delete methods except explicit, owner-approved
#   features; keep transactions short (SQLite single writer).
# TESTS: add tests/unit/test_repositories.py in M5 with an in-memory engine: round-trip a
#   Workflow; events come back ordered by seq; list_after filters correctly.
# REFERENCES: SQLModel docs "Read Data - SELECT", "Update Data"; Python docs
#   "asyncio.to_thread".
# =====================================================================================
"""Repositories for workflows, runs, step runs and events."""

from __future__ import annotations

from typing import Any

from sqlalchemy.engine import Engine

from app.workflow.models import Event, EventType, Run, RunStatus, StepRun, Workflow


class WorkflowRepository:
    """CRUD for workflows (and their saved/scheduled flags)."""

    def __init__(self, engine: Engine) -> None:
        """Store the engine."""
        raise NotImplementedError("Milestone M5")

    def save(self, workflow: Workflow) -> None:
        """Insert or update a workflow."""
        raise NotImplementedError("Milestone M5")

    def get(self, workflow_id: str) -> Workflow | None:
        """Load one workflow."""
        raise NotImplementedError("Milestone M5")

    def list_workflows(self, saved_only: bool = False, limit: int = 50) -> list[Workflow]:
        """List recent workflows."""
        raise NotImplementedError("Milestone M8")

    def set_saved(self, workflow_id: str, saved: bool) -> None:
        """Mark a workflow as saved in the library."""
        raise NotImplementedError("Milestone M8")

    def set_schedule(self, workflow_id: str, cron: str | None) -> None:
        """Store or clear a cron schedule."""
        raise NotImplementedError("Milestone M8")

    def list_scheduled(self) -> list[tuple[str, str]]:
        """Return (workflow_id, cron) pairs for all scheduled workflows."""
        raise NotImplementedError("Milestone M8")


class RunRepository:
    """CRUD for runs and step runs."""

    def __init__(self, engine: Engine) -> None:
        """Store the engine."""
        raise NotImplementedError("Milestone M5")

    def create_run(self, workflow_id: str, trigger: str) -> Run:
        """Insert a pending run."""
        raise NotImplementedError("Milestone M5")

    def set_run_status(self, run_id: str, status: RunStatus) -> None:
        """Update a run's status (and finished_at for terminal states)."""
        raise NotImplementedError("Milestone M5")

    def get_run(self, run_id: str) -> Run | None:
        """Load one run."""
        raise NotImplementedError("Milestone M5")

    def upsert_step_run(self, step_run: StepRun) -> None:
        """Insert or update one step attempt."""
        raise NotImplementedError("Milestone M5")

    def list_step_runs(self, run_id: str) -> list[StepRun]:
        """All step attempts of a run."""
        raise NotImplementedError("Milestone M5")

    def latest_step_run(self, run_id: str, step_id: str) -> StepRun | None:
        """The most recent attempt of one step."""
        raise NotImplementedError("Milestone M7")


class EventRepository:
    """Append-only event log."""

    def __init__(self, engine: Engine) -> None:
        """Store the engine."""
        raise NotImplementedError("Milestone M5")

    def append(
        self, run_id: str, type: EventType, payload: dict[str, Any], step_id: str | None
    ) -> Event:
        """Insert an event and return it with its sequence number."""
        raise NotImplementedError("Milestone M5")

    def list_after(self, run_id: str, after_seq: int) -> list[Event]:
        """Events of a run with seq > after_seq, ordered by seq."""
        raise NotImplementedError("Milestone M5")
