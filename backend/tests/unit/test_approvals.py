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
