# =====================================================================================
# backend/app/workflow/approvals.py
# PURPOSE: pause a step in `awaiting_approval` until a human approves or rejects it through the
#   API, with a timeout. This is the last line of defence before a write/destructive tool runs.
# MILESTONE: M5 (hardened in M8 for scheduled runs). Changes need owner approval (CLAUDE.md).
# LEARN FIRST: asyncio.Future / asyncio.Event as one-shot signals, timeouts, race conditions
#   (decision arriving before/after wait), audit trails (ROADMAP M5, M8).
#
# CONTENTS TO IMPLEMENT:
#   class ApprovalDecision(BaseModel): approved: bool; decided_at: datetime;
#       note: str | None; reason: Literal["user", "timeout", "cancelled"]
#   class ApprovalNotPendingError(Exception)   -> 409 in the API
#   class ApprovalGate:
#     __init__(events: EventBus, default_timeout_s: float)
#     async wait(run_id: str, step_id: str, timeout_s: float | None = None) -> ApprovalDecision
#         create a Future keyed by (run_id, step_id) BEFORE emitting approval_requested;
#         await with timeout -> on timeout return rejected(reason="timeout"); always remove the
#         key in finally.
#     def decide(run_id: str, step_id: str, approved: bool, note: str | None) -> None
#         raise ApprovalNotPendingError if no pending future (no pre-approving!); set result
#         once; emit approval_decided (persisted = audit log).
#     def cancel_run(run_id: str) -> None    — resolve all pending for that run as rejected
#     def pending(run_id: str) -> list[str]  — step ids waiting (for UI on reconnect)
#
# EDGE CASES & SAFETY: a decision can only be made for a step that is CURRENTLY waiting; double
#   decide -> 409; rejection/timeout => step skipped, never run; scheduled runs (M8) wait like
#   manual ones (no unattended destructive actions); default deny on any error.
# TESTS: tests/unit/test_approvals.py — destructive step never calls the fake gateway without
#   approval; approve -> runs; reject -> skipped; timeout -> skipped; decide on non-pending ->
#   error; cancel_run resolves waits.
# REFERENCES: Python docs "asyncio Futures", "asyncio.wait_for"; OWASP "LLM06 Excessive Agency"
#   (human-in-the-loop).
# =====================================================================================
"""Human approval gate for risky steps."""

from __future__ import annotations

from pydantic import BaseModel

from app.workflow.events import EventBus


class ApprovalDecision(BaseModel):
    """Outcome of an approval wait. TODO(M5): approved, decided_at, note, reason."""


class ApprovalNotPendingError(Exception):
    """No step with that id is currently awaiting approval in that run."""


class ApprovalGate:
    """Tracks pending approvals and resolves them from API decisions."""

    def __init__(self, events: EventBus, default_timeout_s: float) -> None:
        """Store dependencies; no approvals are pending initially."""
        raise NotImplementedError("Milestone M5")

    async def wait(
        self, run_id: str, step_id: str, timeout_s: float | None = None
    ) -> ApprovalDecision:
        """Block until the step is approved, rejected, timed out or cancelled."""
        raise NotImplementedError("Milestone M5")

    def decide(self, run_id: str, step_id: str, approved: bool, note: str | None) -> None:
        """Resolve a pending approval; error if none is pending."""
        raise NotImplementedError("Milestone M5")

    def cancel_run(self, run_id: str) -> None:
        """Reject every pending approval of a run."""
        raise NotImplementedError("Milestone M5")

    def pending(self, run_id: str) -> list[str]:
        """Step ids currently awaiting approval in a run."""
        raise NotImplementedError("Milestone M5")
