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


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """In-process event bus with persistence."""
#
# from __future__ import annotations
#
# import asyncio
# from typing import Any
#
# from app.db.repositories import EventRepository
# from app.workflow.models import Event, EventType
#
#
# # Subscription: one WebSocket client's "mailbox" for one run.
# # The queue is BOUNDED: if a slow client falls 1000 events behind we mark it
# # `overflowed`; the WebSocket route then closes it and the client reconnects + replays
# # from the database. That way one slow browser can never use unlimited memory.
# class Subscription:
#     """Live event stream for one run."""
#
#     def __init__(self, bus: EventBus, run_id: str, queue_size: int) -> None:
#         """Create the queue; the bus calls _offer() for every new event."""
#         self._bus = bus
#         self.run_id = run_id
#         self.queue: asyncio.Queue[Event] = asyncio.Queue(maxsize=queue_size)
#         self.overflowed = False
#
#     def _offer(self, event: Event) -> None:
#         """Called by the bus; never blocks the publisher."""
#         try:
#             self.queue.put_nowait(event)
#         except asyncio.QueueFull:
#             self.overflowed = True
#
#     async def get(self) -> Event:
#         """Wait for the next live event."""
#         return await self.queue.get()
#
#     def __aiter__(self) -> Subscription:
#         """`async for event in subscription:` support."""
#         return self
#
#     async def __anext__(self) -> Event:
#         """Next event (iteration never ends by itself; call close())."""
#         return await self.get()
#
#     def close(self) -> None:
#         """Stop receiving events (idempotent)."""
#         self._bus._unsubscribe(self)
#
#     def __enter__(self) -> Subscription:
#         """`with bus.subscribe(run_id) as sub:` closes automatically."""
#         return self
#
#     def __exit__(self, *exc: object) -> None:
#         """Always unsubscribe."""
#         self.close()
#
#
# class EventBus:
#     """Persists events and fans them out to subscribers."""
#
#     def __init__(self, repo: EventRepository, queue_size: int = 1000) -> None:
#         """Store the repository; no subscribers initially."""
#         self.repo = repo
#         self.queue_size = queue_size
#         self._subs: dict[str, list[Subscription]] = {}
#
#     # publish: PERSIST FIRST, then broadcast. If a client reconnects it replays from the
#     # DB, so anything a live client saw is guaranteed to be in the DB too.
#     async def publish(
#         self,
#         run_id: str,
#         type: EventType,
#         payload: dict[str, Any],
#         step_id: str | None = None,
#     ) -> Event:
#         """Persist then broadcast one event."""
#         event = await asyncio.to_thread(self.repo.append, run_id, type, payload, step_id)
#         for sub in list(self._subs.get(run_id, [])):
#             sub._offer(event)
#         return event
#
#     def subscribe(self, run_id: str) -> Subscription:
#         """Start receiving live events for a run."""
#         sub = Subscription(self, run_id, self.queue_size)
#         self._subs.setdefault(run_id, []).append(sub)
#         return sub
#
#     def _unsubscribe(self, sub: Subscription) -> None:
#         """Remove one subscription (used by Subscription.close)."""
#         subs = self._subs.get(sub.run_id, [])
#         if sub in subs:
#             subs.remove(sub)
#         if not subs:
#             self._subs.pop(sub.run_id, None)
#
#     async def replay(self, run_id: str, after_seq: int = 0) -> list[Event]:
#         """Return persisted events with seq greater than after_seq."""
#         return await asyncio.to_thread(self.repo.list_after, run_id, after_seq)
