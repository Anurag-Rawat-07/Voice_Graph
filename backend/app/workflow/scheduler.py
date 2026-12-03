# =====================================================================================
# backend/app/workflow/scheduler.py
# PURPOSE: run saved workflows on a cron schedule using APScheduler's AsyncIOScheduler.
# MILESTONE: M8.
# LEARN FIRST: cron expressions, APScheduler 3.x (AsyncIOScheduler, CronTrigger, job ids,
#   misfire_grace_time, coalesce), restoring jobs on startup (ROADMAP M8).
#
# CONTENTS TO IMPLEMENT:
#   class WorkflowScheduler:
#     __init__(executor: Executor, repo: WorkflowRepository, timezone: str = "UTC")
#     start() -> None      — create AsyncIOScheduler; reload schedules from the DB
#                            (saved workflows with a cron) — the DB is the source of truth, so
#                            no APScheduler job store is needed.
#     shutdown() -> None   — scheduler.shutdown(wait=False)
#     schedule(workflow_id: str, cron: str) -> None
#         CronTrigger.from_crontab(cron) (ValueError -> 422 in the API); job id =
#         f"wf:{workflow_id}"; replace_existing=True; coalesce=True; max_instances=1
#     unschedule(workflow_id: str) -> None
#     async _fire(workflow_id: str) -> None
#         load workflow; create Run(trigger="schedule"); await executor.run(...)
#
# EDGE CASES & SAFETY: scheduled runs follow the same approval rules — risky steps wait for a
#   human (and time out to skipped); minimum interval (e.g. 5 minutes) to protect free-tier
#   quotas; skip if a previous run of the same workflow is still active.
# TESTS: add tests/unit/test_scheduler.py in M8 — invalid cron rejected; schedule/unschedule
#   idempotent; _fire creates a run with trigger=schedule (fake executor).
# REFERENCES: APScheduler 3.x docs "User guide", "apscheduler.triggers.cron".
# =====================================================================================
"""Cron scheduling for saved workflows."""

from __future__ import annotations

from app.db.repositories import WorkflowRepository
from app.workflow.executor import Executor


class WorkflowScheduler:
    """Schedules saved workflows with APScheduler."""

    def __init__(self, executor: Executor, repo: WorkflowRepository, timezone: str = "UTC") -> None:
        """Store dependencies; the scheduler is created in start()."""
        raise NotImplementedError("Milestone M8")

    def start(self) -> None:
        """Start the scheduler and restore schedules from the database."""
        raise NotImplementedError("Milestone M8")

    def shutdown(self) -> None:
        """Stop the scheduler without waiting for running jobs."""
        raise NotImplementedError("Milestone M8")

    def schedule(self, workflow_id: str, cron: str) -> None:
        """Create or replace the cron job for a workflow."""
        raise NotImplementedError("Milestone M8")

    def unschedule(self, workflow_id: str) -> None:
        """Remove a workflow's job if present."""
        raise NotImplementedError("Milestone M8")


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Cron scheduling for saved workflows."""
#
# from __future__ import annotations
#
# import asyncio
# from datetime import datetime, timedelta, timezone
#
# from apscheduler.schedulers.asyncio import AsyncIOScheduler  # type: ignore[import-untyped]
# from apscheduler.triggers.cron import CronTrigger  # type: ignore[import-untyped]
#
# from app.db.repositories import WorkflowRepository
# from app.logging import get_logger
# from app.workflow.executor import Executor
#
# log = get_logger(__name__)
# MIN_INTERVAL = timedelta(minutes=5)  # protects free-tier quotas
#
#
# # make_trigger: "0 9 * * 1-5" (minute hour day month weekday) -> CronTrigger.
# # Raises ValueError for bad syntax or schedules more frequent than MIN_INTERVAL.
# # The route turns ValueError into HTTP 422.
# def make_trigger(cron: str, timezone_name: str = "UTC") -> CronTrigger:
#     """Parse and check a 5-field cron expression."""
#     trigger = CronTrigger.from_crontab(cron, timezone=timezone_name)
#     now = datetime.now(timezone.utc)
#     first = trigger.get_next_fire_time(None, now)
#     second = trigger.get_next_fire_time(first, first) if first else None
#     if first and second and second - first < MIN_INTERVAL:
#         raise ValueError("schedule runs more often than every 5 minutes")
#     return trigger
#
#
# class WorkflowScheduler:
#     """Schedules saved workflows with APScheduler.
#
#     The DATABASE is the source of truth (workflow.schedule column). On start we re-create
#     every job from it, so APScheduler needs no job store of its own.
#     """
#
#     def __init__(
#         self, executor: Executor, repo: WorkflowRepository, timezone: str = "UTC"
#     ) -> None:
#         """Store dependencies; the scheduler is created in start()."""
#         self.executor = executor
#         self.repo = repo
#         self.timezone = timezone
#         self._scheduler: AsyncIOScheduler | None = None
#
#     def start(self) -> None:
#         """Start the scheduler and restore schedules from the database."""
#         self._scheduler = AsyncIOScheduler(timezone=self.timezone)
#         self._scheduler.start()
#         for workflow_id, cron in self.repo.list_scheduled():
#             try:
#                 self.schedule(workflow_id, cron)
#             except ValueError:
#                 log.warning("invalid_stored_schedule", workflow_id=workflow_id)
#
#     def shutdown(self) -> None:
#         """Stop the scheduler without waiting for running jobs."""
#         if self._scheduler is not None and self._scheduler.running:
#             self._scheduler.shutdown(wait=False)
#
#     # schedule: job id "wf:<id>" + replace_existing=True makes this idempotent.
#     # coalesce=True: if several runs were missed (app was down), run once, not N times.
#     # max_instances=1: never two scheduled runs of the same workflow at the same time.
#     def schedule(self, workflow_id: str, cron: str) -> None:
#         """Create or replace the cron job for a workflow."""
#         if self._scheduler is None:
#             raise RuntimeError("scheduler not started")
#         self._scheduler.add_job(
#             self._fire,
#             make_trigger(cron, self.timezone),
#             args=[workflow_id],
#             id=f"wf:{workflow_id}",
#             replace_existing=True,
#             coalesce=True,
#             max_instances=1,
#         )
#
#     def unschedule(self, workflow_id: str) -> None:
#         """Remove a workflow's job if present."""
#         if self._scheduler is not None and self._scheduler.get_job(f"wf:{workflow_id}"):
#             self._scheduler.remove_job(f"wf:{workflow_id}")
#
#     # _fire: a scheduled run is a NORMAL run with trigger="schedule": risky steps still
#     # wait for a human and time out to "skipped" - nothing destructive runs unattended.
#     async def _fire(self, workflow_id: str) -> None:
#         """Start a scheduled run unless one is already active."""
#         workflow = await asyncio.to_thread(self.repo.get, workflow_id)
#         if workflow is None:
#             return
#         active = await asyncio.to_thread(self.executor.repo.active_run_for, workflow_id)
#         if active is not None:
#             log.info("scheduled_run_skipped_active", workflow_id=workflow_id)
#             return
#         await self.executor.start(workflow, trigger="schedule")
