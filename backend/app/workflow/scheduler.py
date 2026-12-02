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
