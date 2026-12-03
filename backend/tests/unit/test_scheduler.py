# =====================================================================================
# backend/tests/unit/test_scheduler.py
# PURPOSE: unit tests for app.workflow.scheduler.
# MILESTONE: M8.
# LEARN FIRST: see the module under test.
# CONTENTS TO IMPLEMENT: the tests in the reference block below.
# EDGE CASES & SAFETY: no network, no real providers (fakes from conftest.py).
# TESTS: this IS the test module.
# REFERENCES: pytest docs "Fixtures"; pytest-asyncio docs.
# =====================================================================================
"""Tests for app.workflow.scheduler."""

# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Tests for app.workflow.scheduler."""
#
# from typing import Any
#
# import pytest
# from sqlalchemy.engine import Engine
#
# from app.db.repositories import WorkflowRepository
# from app.workflow.models import Workflow
# from app.workflow.scheduler import WorkflowScheduler, make_trigger
# from tests.conftest import make_step
#
#
# class FakeExecutor:
#     """Records start() calls instead of running anything."""
#
#     def __init__(self, repo: Any) -> None:
#         self.repo = repo
#         self.started: list[tuple[str, str]] = []
#
#     async def start(self, workflow: Workflow, trigger: str = "manual") -> str:
#         self.started.append((workflow.id, trigger))
#         return "run1"
#
#
# def test_invalid_cron_rejected() -> None:
#     with pytest.raises(ValueError):
#         make_trigger("not a cron")
#
#
# def test_too_frequent_cron_rejected() -> None:
#     with pytest.raises(ValueError, match="5 minutes"):
#         make_trigger("* * * * *")
#
#
# async def test_schedule_and_unschedule_are_idempotent(engine: Engine, executor: Any) -> None:
#     sched = WorkflowScheduler(executor, WorkflowRepository(engine))
#     sched.start()
#     sched.schedule("wf1", "0 9 * * 1-5")
#     sched.schedule("wf1", "0 10 * * 1-5")  # replaces, no duplicate job
#     sched.unschedule("wf1")
#     sched.unschedule("wf1")
#     sched.shutdown()
#
#
# async def test_fire_creates_a_scheduled_run(engine: Engine, executor: Any) -> None:
#     workflows = WorkflowRepository(engine)
#     wf = Workflow(title="t", steps=[make_step("a")])
#     workflows.save(wf)
#     fake = FakeExecutor(executor.repo)
#     await WorkflowScheduler(fake, workflows)._fire(wf.id)
#     assert fake.started == [(wf.id, "schedule")]
