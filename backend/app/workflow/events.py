# =====================================================================================
# backend/app/workflow/events.py
# PURPOSE: in-process event bus: every state change is persisted as an Event (with a monotonic
#   seq) and then fanned out to live subscribers (WebSocket connections) of that run.
# MILESTONE: M5.
# LEARN FIRST: publish/subscribe, asyncio.Queue, persist-then-publish ordering, bounded queues
#   and slow consumers (ROADMAP M5).
#
# CONTENTS TO IMPLEMENT:
#   class EventBus:
#     __init__(repo: EventRepository, queue_size: int = 1000)
#     async publish(run_id: str, type: EventType, payload: dict[str, Any],
#                   step_id: str | None = None) -> Event
#         1. persist via repo.append(...) (in a thread for sync SQLite) -> Event with seq
#         2. put_nowait into each subscriber queue of run_id; on QueueFull mark that
#            subscriber overflowed (ws_events closes it; client reconnects and replays)
#         3. return the Event
#     def subscribe(run_id: str) -> Subscription
#         Subscription: async iterator over Events + close(); context manager friendly
#     async replay(run_id: str, after_seq: int = 0) -> list[Event]   — repo.list_after(...)
#   Payload conventions (mirror in frontend/src/lib/types.ts):
#     step_status: {status, attempt, duration_ms?, error?, output_preview?}
#     approval_requested: {risk, tool, server, arguments_preview}
#     run_finished: {status}
#
# EDGE CASES & SAFETY: persist BEFORE publish so replay never misses what live clients saw;
#   payload previews are truncated; single process only (multi-worker would need Redis or
#   Postgres LISTEN/NOTIFY — ADR if ever needed).
# TESTS: covered by test_executor.py (events order) and test_api.py (WS replay + live).
# REFERENCES: Python docs "asyncio Queues"; Martin Fowler "Event Sourcing" (concept).
# =====================================================================================
"""In-process event bus with persistence."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

from app.db.repositories import EventRepository
from app.workflow.models import Event, EventType


class Subscription:
    """Live event stream for one run. TODO(M5): queue, overflow flag, close()."""

    def __aiter__(self) -> AsyncIterator[Event]:
        """Iterate over live events."""
        raise NotImplementedError("Milestone M5")


class EventBus:
    """Persists events and fans them out to subscribers."""

    def __init__(self, repo: EventRepository, queue_size: int = 1000) -> None:
        """Store the repository; no subscribers initially."""
        raise NotImplementedError("Milestone M5")

    async def publish(
        self,
        run_id: str,
        type: EventType,
        payload: dict[str, Any],
        step_id: str | None = None,
    ) -> Event:
        """Persist then broadcast one event."""
        raise NotImplementedError("Milestone M5")

    def subscribe(self, run_id: str) -> Subscription:
        """Start receiving live events for a run."""
        raise NotImplementedError("Milestone M5")

    async def replay(self, run_id: str, after_seq: int = 0) -> list[Event]:
        """Return persisted events with seq greater than after_seq."""
        raise NotImplementedError("Milestone M5")
