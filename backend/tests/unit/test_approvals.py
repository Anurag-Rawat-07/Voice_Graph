# =====================================================================================
# backend/tests/unit/test_approvals.py
# PURPOSE: the most important safety tests: a write/destructive step NEVER reaches the gateway
#   without an explicit human approval, whatever the planner or client says.
# MILESTONE: M5 (extended in M8 for scheduled runs).
# LEARN FIRST: human-in-the-loop controls, asyncio futures (ROADMAP M5).
# CONTENTS TO IMPLEMENT: the tests below; assert on FakeGateway's call log.
# EDGE CASES & SAFETY: these tests must never be deleted or weakened (CLAUDE.md).
# REFERENCES: OWASP "LLM06 Excessive Agency".
# =====================================================================================
"""Tests for app.workflow.approvals and the executor's approval gate."""

import pytest

from app.workflow.approvals import (  # noqa: F401  (used once implemented)
    ApprovalGate,
    ApprovalNotPendingError,
)

pytestmark = pytest.mark.skip(reason="TODO(M5): implement app.workflow.approvals")


async def test_destructive_step_waits_and_does_not_call_gateway() -> None:
    """delete_note step -> awaiting_approval; FakeGateway has zero calls while waiting."""


async def test_planner_flag_false_cannot_bypass_approval() -> None:
    """Destructive step with requires_approval=False still waits for approval."""


async def test_approve_runs_the_step() -> None:
    """decide(approved=True) -> step runs and succeeds."""


async def test_reject_skips_the_step() -> None:
    """decide(approved=False) -> step skipped, gateway never called."""


async def test_timeout_counts_as_rejection() -> None:
    """No decision within timeout -> skipped with reason 'timeout'."""


async def test_cannot_pre_approve_a_step_that_is_not_waiting() -> None:
    """decide() for a step not awaiting approval raises ApprovalNotPendingError."""


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Tests for app.workflow.approvals and the executor's approval gate."""
#
# import asyncio
#
# import pytest
#
# from app.workflow.approvals import ApprovalGate, ApprovalNotPendingError
# from app.workflow.executor import Executor
# from app.workflow.models import RunStatus, StepStatus, Workflow
# from tests.conftest import FakeGateway, make_step
#
#
# def delete_step(**kw: object) -> Workflow:
#     step = make_step("d", tool="delete_note", arguments={"note_id": 1}, **kw)
#     return Workflow(title="t", steps=[step])
#
#
# async def wait_until_pending(gate: ApprovalGate, run_id: str) -> None:
#     """Poll until the executor is waiting for approval (max ~1 s)."""
#     for _ in range(100):
#         if gate.pending(run_id):
#             return
#         await asyncio.sleep(0.01)
#     raise AssertionError("step never reached awaiting_approval")
#
#
# async def start(executor: Executor, wf: Workflow) -> tuple[str, "asyncio.Task[RunStatus]"]:
#     run_row = executor.repo.create_run(wf.id, "manual")
#     return run_row.id, asyncio.create_task(executor.run(wf, run_row.id))
#
#
# async def test_destructive_step_waits_and_does_not_call_gateway(
#     executor: Executor, approvals: ApprovalGate, fake_gateway: FakeGateway
# ) -> None:
#     run_id, task = await start(executor, delete_step())
#     await wait_until_pending(approvals, run_id)
#     assert fake_gateway.calls == []  # nothing happened while waiting
#     approvals.cancel_run(run_id)
#     await task
#
#
# async def test_planner_flag_false_cannot_bypass_approval(
#     executor: Executor, approvals: ApprovalGate
# ) -> None:
#     run_id, task = await start(executor, delete_step(requires_approval=False))
#     await wait_until_pending(approvals, run_id)  # still waits
#     approvals.cancel_run(run_id)
#     await task
#
#
# async def test_approve_runs_the_step(
#     executor: Executor, approvals: ApprovalGate, fake_gateway: FakeGateway
# ) -> None:
#     run_id, task = await start(executor, delete_step())
#     await wait_until_pending(approvals, run_id)
#     approvals.decide(run_id, "d", approved=True, note=None)
#     assert await task == RunStatus.succeeded
#     assert [c[0] for c in fake_gateway.calls] == ["delete_note"]
#
#
# async def test_reject_skips_the_step(
#     executor: Executor, approvals: ApprovalGate, fake_gateway: FakeGateway
# ) -> None:
#     run_id, task = await start(executor, delete_step())
#     await wait_until_pending(approvals, run_id)
#     approvals.decide(run_id, "d", approved=False, note="no thanks")
#     await task
#     assert executor.repo.latest_step_run(run_id, "d").status == StepStatus.skipped
#     assert fake_gateway.calls == []
#
#
# async def test_timeout_counts_as_rejection(approvals: ApprovalGate) -> None:
#     decision = await approvals.wait("run1", "d", timeout_s=0.05)
#     assert decision.approved is False and decision.reason == "timeout"
#
#
# async def test_cannot_pre_approve_a_step_that_is_not_waiting(approvals: ApprovalGate) -> None:
#     with pytest.raises(ApprovalNotPendingError):
#         approvals.decide("run1", "future_step", approved=True, note=None)
