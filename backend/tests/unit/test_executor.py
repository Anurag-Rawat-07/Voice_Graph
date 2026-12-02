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
