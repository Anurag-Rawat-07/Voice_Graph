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


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Human approval gate for risky steps."""
#
# from __future__ import annotations
#
# import asyncio
# from datetime import datetime
# from typing import Any, Literal
#
# from pydantic import BaseModel
#
# from app.workflow.events import EventBus
# from app.workflow.models import EventType, utc_now
#
#
# class ApprovalDecision(BaseModel):
#     """Outcome of an approval wait."""
#
#     approved: bool
#     decided_at: datetime
#     note: str | None = None
#     reason: Literal["user", "timeout", "cancelled"] = "user"
#
#
# class ApprovalNotPendingError(Exception):
#     """No step with that id is currently awaiting approval in that run."""
#
#
# def _rejected(reason: Literal["timeout", "cancelled"]) -> ApprovalDecision:
#     """A 'no' decision that was not made by a human."""
#     return ApprovalDecision(approved=False, decided_at=utc_now(), reason=reason)
#
#
# # How it works: wait() creates an asyncio.Future (a box that will receive ONE value
# # later) and awaits it. The API route calls decide(), which puts the decision in the
# # box, which wakes up wait(). No future in the dict = nothing is waiting = 409.
# class ApprovalGate:
#     """Tracks pending approvals and resolves them from API decisions."""
#
#     def __init__(self, events: EventBus, default_timeout_s: float) -> None:
#         """Store dependencies; no approvals are pending initially."""
#         self.events = events
#         self.default_timeout_s = default_timeout_s
#         self._pending: dict[tuple[str, str], asyncio.Future[ApprovalDecision]] = {}
#
#     # wait: register the future BEFORE announcing approval_requested, so a very fast
#     # user click can never arrive before we are ready to receive it.
#     # Timeout = rejection (default deny). The key is always removed in `finally`.
#     async def wait(
#         self,
#         run_id: str,
#         step_id: str,
#         timeout_s: float | None = None,
#         details: dict[str, Any] | None = None,
#     ) -> ApprovalDecision:
#         """Block until the step is approved, rejected, timed out or cancelled."""
#         key = (run_id, step_id)
#         future: asyncio.Future[ApprovalDecision] = asyncio.get_running_loop().create_future()
#         self._pending[key] = future
#         try:
#             await self.events.publish(
#                 run_id, EventType.approval_requested, details or {}, step_id
#             )
#             try:
#                 decision = await asyncio.wait_for(future, timeout_s or self.default_timeout_s)
#             except asyncio.TimeoutError:
#                 decision = _rejected("timeout")
#         finally:
#             self._pending.pop(key, None)
#         payload = {
#             "approved": decision.approved,
#             "reason": decision.reason,
#             "note": decision.note,
#         }
#         await self.events.publish(run_id, EventType.approval_decided, payload, step_id)
#         return decision
#
#     # decide: only for a step that is waiting RIGHT NOW (you cannot pre-approve a future
#     # step, and you cannot decide twice).
#     def decide(self, run_id: str, step_id: str, approved: bool, note: str | None) -> None:
#         """Resolve a pending approval; error if none is pending."""
#         future = self._pending.get((run_id, step_id))
#         if future is None or future.done():
#             raise ApprovalNotPendingError(f"step {step_id} is not awaiting approval")
#         future.set_result(ApprovalDecision(approved=approved, decided_at=utc_now(), note=note))
#
#     def cancel_run(self, run_id: str) -> None:
#         """Reject every pending approval of a run."""
#         for (rid, _), future in list(self._pending.items()):
#             if rid == run_id and not future.done():
#                 future.set_result(_rejected("cancelled"))
#
#     def pending(self, run_id: str) -> list[str]:
#         """Step ids currently awaiting approval in a run."""
#         return [sid for (rid, sid) in self._pending if rid == run_id]
