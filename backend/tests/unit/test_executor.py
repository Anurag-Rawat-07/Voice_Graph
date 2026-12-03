# =====================================================================================
# backend/tests/unit/test_executor.py
# PURPOSE: the DAG executor runs layers in parallel, retries, times out, propagates failures to
#   dependants only, supports cancel, and emits events in order. Uses FakeGateway + in-memory DB.
# MILESTONE: M5 (M7 adds retry_step tests).
# LEARN FIRST: testing concurrency deterministically with asyncio.Event (not sleeps), fakes
#   (ROADMAP M5).
# CONTENTS TO IMPLEMENT: the tests below.
# EDGE CASES & SAFETY: keep timeouts tiny (0.05 s) so the suite stays fast.
# REFERENCES: Python docs "asyncio Synchronization Primitives"; pytest-asyncio docs.
# =====================================================================================
"""Tests for app.workflow.executor."""

import pytest

from app.workflow.executor import Executor  # noqa: F401  (used once implemented)

pytestmark = pytest.mark.skip(reason="TODO(M5): implement app.workflow.executor")


async def test_independent_steps_run_concurrently() -> None:
    """b and c both start before either finishes (FakeGateway blocks on an asyncio.Event)."""


async def test_retry_succeeds_on_second_attempt() -> None:
    """Transient error then success with max_attempts=2 -> succeeded, attempt == 2."""


async def test_timeout_marks_step_failed() -> None:
    """Tool slower than timeout_s -> failed with a timeout error."""


async def test_failure_skips_descendants_but_not_independent_branch() -> None:
    """a fails -> b (depends on a) skipped; c (independent) succeeded; run status failed."""


async def test_cancel_stops_run_and_emits_terminal_event() -> None:
    """cancel() mid-run -> status cancelled, run_finished event emitted, no further calls."""


async def test_events_are_emitted_in_order() -> None:
    """run_started, step running/succeeded..., run_finished — seq strictly increasing."""


async def test_unallowlisted_tool_fails_without_calling_gateway() -> None:
    """A step whose tool is not allowlisted fails and FakeGateway records no call."""


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Tests for app.workflow.executor."""
#
# import asyncio
# from typing import Any
#
# from app.mcp.gateway_client import ToolCallResult
# from app.workflow.events import EventBus
# from app.workflow.executor import Executor
# from app.workflow.models import EventType, RetryPolicy, RunStatus, Step, StepStatus, Workflow
# from tests.conftest import FakeGateway, fail_then_succeed, make_step
#
#
# async def run(executor: Executor, *steps: Step) -> tuple[str, RunStatus]:
#     """Create a run and execute it to the end."""
#     wf = Workflow(title="t", steps=list(steps))
#     run_row = executor.repo.create_run(wf.id, "manual")
#     return run_row.id, await executor.run(wf, run_row.id)
#
#
# def final_states(executor: Executor, run_id: str) -> dict[str, StepStatus]:
#     return {sr.step_id: sr.status for sr in executor.repo.list_step_runs(run_id)}
#
#
# async def test_independent_steps_run_concurrently(
#     executor: Executor, fake_gateway: FakeGateway
# ) -> None:
#     started: list[str] = []
#     both = asyncio.Event()
#
#     async def blocking(args: dict[str, Any]) -> ToolCallResult:
#         started.append(args["name"])
#         if len(started) == 2:
#             both.set()
#         await asyncio.wait_for(both.wait(), 1)  # times out if steps ran one after another
#         return ToolCallResult(ok=True, content="done")
#
#     fake_gateway.handlers["search_notes"] = blocking
#     b = make_step("b", tool="search_notes", arguments={"name": "b"})
#     c = make_step("c", tool="search_notes", arguments={"name": "c"})
#     _, status = await run(executor, b, c)
#     assert status == RunStatus.succeeded and sorted(started) == ["b", "c"]
#
#
# async def test_retry_succeeds_on_second_attempt(
#     executor: Executor, fake_gateway: FakeGateway
# ) -> None:
#     fake_gateway.handlers["list_notes"] = fail_then_succeed(1)
#     step = make_step("a", retry_policy=RetryPolicy(max_attempts=2, backoff_s=0))
#     run_id, status = await run(executor, step)
#     assert status == RunStatus.succeeded
#     assert executor.repo.latest_step_run(run_id, "a").attempt == 2
#
#
# async def test_timeout_marks_step_failed(executor: Executor, fake_gateway: FakeGateway) -> None:
#     async def slow(args: dict[str, Any]) -> ToolCallResult:
#         await asyncio.sleep(5)
#         return ToolCallResult(ok=True)
#
#     fake_gateway.handlers["list_notes"] = slow
#     run_id, status = await run(executor, make_step("a", timeout_s=1))
#     assert status == RunStatus.failed
#     assert "timed out" in (executor.repo.latest_step_run(run_id, "a").error or "")
#
#
# async def test_failure_skips_descendants_but_not_independent_branch(
#     executor: Executor, fake_gateway: FakeGateway
# ) -> None:
#     fake_gateway.handlers["list_notes"] = fail_then_succeed(99)  # a always fails
#     a, b = make_step("a"), make_step("b", ["a"], tool="search_notes")
#     c = make_step("c", tool="search_notes")
#     run_id, status = await run(executor, a, b, c)
#     states = final_states(executor, run_id)
#     assert status == RunStatus.failed
#     assert (states["a"], states["b"], states["c"]) == (
#         StepStatus.failed,
#         StepStatus.skipped,
#         StepStatus.succeeded,
#     )
#
#
# async def test_cancel_stops_run_and_emits_terminal_event(
#     executor: Executor, fake_gateway: FakeGateway, events: EventBus
# ) -> None:
#     async def forever(args: dict[str, Any]) -> ToolCallResult:
#         await asyncio.sleep(60)
#         return ToolCallResult(ok=True)
#
#     fake_gateway.handlers["list_notes"] = forever
#     run_id = await executor.start(Workflow(title="t", steps=[make_step("a")]))
#     await asyncio.sleep(0.05)
#     await executor.cancel(run_id)
#     await executor.cancel(run_id)  # idempotent
#     history = await events.replay(run_id)
#     assert history[-1].type == EventType.run_finished
#     assert history[-1].payload == {"status": "cancelled"}
#
#
# async def test_events_are_emitted_in_order(executor: Executor, events: EventBus) -> None:
#     run_id, _ = await run(executor, make_step("a"))
#     history = await events.replay(run_id)
#     seqs = [e.seq or 0 for e in history]
#     assert seqs == sorted(seqs) and len(set(seqs)) == len(seqs)
#     assert history[0].type == EventType.run_started
#     assert history[-1].type == EventType.run_finished
#     statuses = [e.payload["status"] for e in history if e.type == EventType.step_status]
#     assert statuses == ["running", "succeeded"]
#
#
# async def test_unallowlisted_tool_fails_without_calling_gateway(
#     executor: Executor, fake_gateway: FakeGateway
# ) -> None:
#     _, status = await run(executor, make_step("x", tool="drop_database"))
#     assert status == RunStatus.failed and fake_gateway.calls == []
