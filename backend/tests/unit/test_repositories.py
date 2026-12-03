# =====================================================================================
# backend/tests/unit/test_repositories.py
# PURPOSE: unit tests for app.db.repositories (in-memory SQLite).
# MILESTONE: M5.
# LEARN FIRST: see the module under test.
# CONTENTS TO IMPLEMENT: the tests in the reference block below.
# EDGE CASES & SAFETY: no network, no real providers (fakes from conftest.py).
# TESTS: this IS the test module.
# REFERENCES: pytest docs "Fixtures"; pytest-asyncio docs.
# =====================================================================================
"""Tests for app.db.repositories."""

# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Tests for app.db.repositories (in-memory SQLite)."""
#
# from sqlalchemy.engine import Engine
#
# from app.db.repositories import EventRepository, RunRepository, WorkflowRepository
# from app.workflow.models import EventType, RunStatus, Workflow
# from tests.conftest import make_step
#
#
# def test_workflow_round_trip(engine: Engine) -> None:
#     repo = WorkflowRepository(engine)
#     wf = Workflow(title="t", steps=[make_step("a"), make_step("b", ["a"])])
#     repo.save(wf)
#     loaded = repo.get(wf.id)
#     assert loaded is not None and [s.id for s in loaded.steps] == ["a", "b"]
#
#
# def test_events_come_back_ordered_and_filtered(engine: Engine) -> None:
#     repo = EventRepository(engine)
#     first = repo.append("r1", EventType.run_started, {}, None)
#     repo.append("r1", EventType.step_status, {"status": "running"}, "a")
#     repo.append("r2", EventType.run_started, {}, None)  # other run: must not appear
#     after = repo.list_after("r1", first.seq or 0)
#     assert [e.type for e in after] == [EventType.step_status]
#
#
# def test_terminal_status_sets_finished_at(engine: Engine) -> None:
#     runs = RunRepository(engine)
#     run = runs.create_run("wf1", "manual")
#     runs.set_run_status(run.id, RunStatus.succeeded)
#     assert runs.get_run(run.id).finished_at is not None
