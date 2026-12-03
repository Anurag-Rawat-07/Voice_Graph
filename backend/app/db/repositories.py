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


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Repositories for workflows, runs, step runs and events."""
#
# from __future__ import annotations
#
# import threading
# from typing import Any
#
# from sqlalchemy.engine import Engine
# from sqlmodel import Session, col, select
#
# from app.workflow.models import (
#     TERMINAL_RUN_STATUSES,
#     Event,
#     EventType,
#     Run,
#     RunStatus,
#     Step,
#     StepRun,
#     Workflow,
#     WorkflowRecord,
#     utc_now,
# )
#
# # The repository pattern: ALL SQL lives here; routes and services call simple methods
# # like repo.get(id). Each method opens a SHORT session (SQLite allows one writer at a
# # time). Methods are sync; async code calls them via asyncio.to_thread(...).
# #
# # _LOCK: our code may call repositories from several threads at once (to_thread). One
# # process-wide lock keeps it simple and safe with SQLite's single-writer model.
# _LOCK = threading.RLock()
#
#
# def _to_workflow(rec: WorkflowRecord) -> Workflow:
#     """Database row -> domain model."""
#     return Workflow(
#         id=rec.id,
#         title=rec.title,
#         transcript=rec.transcript,
#         steps=[Step.model_validate(s) for s in rec.steps_json],
#         created_at=rec.created_at,
#     )
#
#
# class WorkflowRepository:
#     """CRUD for workflows (and their saved/scheduled flags)."""
#
#     def __init__(self, engine: Engine) -> None:
#         """Store the engine."""
#         self.engine = engine
#
#     # save = "upsert": update the row if it exists, otherwise insert it. The saved flag
#     # and schedule are kept when a workflow is edited.
#     def save(self, workflow: Workflow) -> None:
#         """Insert or update a workflow."""
#         steps = [s.model_dump(mode="json") for s in workflow.steps]
#         with _LOCK, Session(self.engine) as s:
#             rec = s.get(WorkflowRecord, workflow.id)
#             if rec is None:
#                 rec = WorkflowRecord(
#                     id=workflow.id,
#                     title=workflow.title,
#                     transcript=workflow.transcript,
#                     steps_json=steps,
#                     created_at=workflow.created_at,
#                 )
#             else:
#                 rec.title, rec.transcript, rec.steps_json = (
#                     workflow.title,
#                     workflow.transcript,
#                     steps,
#                 )
#             s.add(rec)
#             s.commit()
#
#     def get(self, workflow_id: str) -> Workflow | None:
#         """Load one workflow."""
#         rec = self.get_record(workflow_id)
#         return _to_workflow(rec) if rec else None
#
#     def get_record(self, workflow_id: str) -> WorkflowRecord | None:
#         """Load the raw row (includes saved/schedule)."""
#         with _LOCK, Session(self.engine) as s:
#             return s.get(WorkflowRecord, workflow_id)
#
#     def list_records(self, saved_only: bool = False, limit: int = 50) -> list[WorkflowRecord]:
#         """Newest first; used for the library (summaries)."""
#         query = (
#             select(WorkflowRecord).order_by(col(WorkflowRecord.created_at).desc()).limit(limit)
#         )
#         if saved_only:
#             query = query.where(col(WorkflowRecord.saved).is_(True))
#         with _LOCK, Session(self.engine) as s:
#             return list(s.exec(query).all())
#
#     def list_workflows(self, saved_only: bool = False, limit: int = 50) -> list[Workflow]:
#         """List recent workflows."""
#         return [_to_workflow(r) for r in self.list_records(saved_only, limit)]
#
#     def _update(self, workflow_id: str, **fields: Any) -> None:
#         """Set some columns on one row (KeyError if it does not exist)."""
#         with _LOCK, Session(self.engine) as s:
#             rec = s.get(WorkflowRecord, workflow_id)
#             if rec is None:
#                 raise KeyError(workflow_id)
#             for name, value in fields.items():
#                 setattr(rec, name, value)
#             s.add(rec)
#             s.commit()
#
#     def set_saved(self, workflow_id: str, saved: bool) -> None:
#         """Mark a workflow as saved in the library."""
#         self._update(workflow_id, saved=saved)
#
#     def set_schedule(self, workflow_id: str, cron: str | None) -> None:
#         """Store or clear a cron schedule."""
#         self._update(workflow_id, schedule=cron)
#
#     def list_scheduled(self) -> list[tuple[str, str]]:
#         """Return (workflow_id, cron) pairs for all scheduled workflows."""
#         query = select(WorkflowRecord).where(col(WorkflowRecord.schedule).is_not(None))
#         with _LOCK, Session(self.engine) as s:
#             return [(r.id, r.schedule) for r in s.exec(query).all() if r.schedule]
#
#
# class RunRepository:
#     """CRUD for runs and step runs."""
#
#     def __init__(self, engine: Engine) -> None:
#         """Store the engine."""
#         self.engine = engine
#
#     def create_run(self, workflow_id: str, trigger: str) -> Run:
#         """Insert a pending run."""
#         run = Run(workflow_id=workflow_id, trigger=trigger)
#         with _LOCK, Session(self.engine) as s:
#             s.add(run)
#             s.commit()
#             s.refresh(run)  # reload so the returned object has every column filled
#             return run
#
#     def set_run_status(self, run_id: str, status: RunStatus) -> None:
#         """Update a run's status (and finished_at for terminal states)."""
#         with _LOCK, Session(self.engine) as s:
#             run = s.get(Run, run_id)
#             if run is None:
#                 return
#             run.status = status
#             if status in TERMINAL_RUN_STATUSES:
#                 run.finished_at = utc_now()
#             s.add(run)
#             s.commit()
#
#     def get_run(self, run_id: str) -> Run | None:
#         """Load one run."""
#         with _LOCK, Session(self.engine) as s:
#             return s.get(Run, run_id)
#
#     def active_run_for(self, workflow_id: str) -> Run | None:
#         """A pending/running run of this workflow, if any (one at a time per workflow)."""
#         active = [RunStatus.pending, RunStatus.running]
#         query = select(Run).where(Run.workflow_id == workflow_id, col(Run.status).in_(active))
#         with _LOCK, Session(self.engine) as s:
#             found: Run | None = s.exec(query).first()
#             return found
#
#     def upsert_step_run(self, step_run: StepRun) -> None:
#         """Insert or update one step attempt (merge = insert if new id, else update)."""
#         with _LOCK, Session(self.engine) as s:
#             merged = s.merge(step_run)
#             s.commit()
#             step_run.id = merged.id
#
#     def list_step_runs(self, run_id: str) -> list[StepRun]:
#         """All step attempts of a run."""
#         query = select(StepRun).where(StepRun.run_id == run_id).order_by(col(StepRun.id))
#         with _LOCK, Session(self.engine) as s:
#             return list(s.exec(query).all())
#
#     def latest_step_run(self, run_id: str, step_id: str) -> StepRun | None:
#         """The most recent attempt of one step."""
#         query = (
#             select(StepRun)
#             .where(StepRun.run_id == run_id, StepRun.step_id == step_id)
#             .order_by(col(StepRun.id).desc())
#         )
#         with _LOCK, Session(self.engine) as s:
#             latest: StepRun | None = s.exec(query).first()
#             return latest
#
#
# class EventRepository:
#     """Append-only event log (no update, no delete)."""
#
#     def __init__(self, engine: Engine) -> None:
#         """Store the engine."""
#         self.engine = engine
#
#     def append(
#         self, run_id: str, type: EventType, payload: dict[str, Any], step_id: str | None
#     ) -> Event:
#         """Insert an event and return it with its sequence number."""
#         ev = Event(run_id=run_id, type=type, payload=payload, step_id=step_id)
#         with _LOCK, Session(self.engine) as s:
#             s.add(ev)
#             s.commit()
#             s.refresh(ev)  # seq is assigned by SQLite (autoincrement primary key)
#             return ev
#
#     def list_after(self, run_id: str, after_seq: int) -> list[Event]:
#         """Events of a run with seq > after_seq, ordered by seq."""
#         query = (
#             select(Event)
#             .where(Event.run_id == run_id, col(Event.seq) > after_seq)
#             .order_by(col(Event.seq))
#         )
#         with _LOCK, Session(self.engine) as s:
#             return list(s.exec(query).all())
