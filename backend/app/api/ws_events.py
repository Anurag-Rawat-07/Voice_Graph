# =====================================================================================
# backend/app/api/ws_events.py
# PURPOSE: stream a run's events to the browser over WebSocket. On connect, replay every event
#   already persisted for the run, then forward live events, so a reconnecting client never
#   misses a state change.
# MILESTONE: M5.
# LEARN FIRST: WebSocket lifecycle in FastAPI, event replay, race between "replay" and
#   "subscribe", backpressure (ROADMAP M5).
#
# CONTENTS TO IMPLEMENT:
#   WS /ws/runs/{run_id}?after=<last_event_seq>
#     1. accept; 404-close (code 4404) if the run does not exist
#     2. SUBSCRIBE FIRST to the event bus (queue), THEN read persisted events with seq > after
#        and send them; then drain the live queue skipping seq <= last sent  (no gaps, no dupes)
#     3. send each Event as JSON {seq, run_id, step_id, type, payload, ts}
#     4. close with code 1000 after the run reaches a terminal state and the queue is drained
#     5. on WebSocketDisconnect: unsubscribe; never cancel the run because a client left
#   Optional: heartbeat ping every 20 s so proxies keep the connection open.
#
# EDGE CASES & SAFETY: tool outputs in payloads are untrusted — the frontend renders them as
#   text, never HTML; cap payload size (truncate large outputs with a flag); per-subscriber
#   bounded queue — if a slow client overflows, close it (it can reconnect and replay).
# TESTS: test_api.py — TestClient websocket receives replayed events then live ones in order;
#   unknown run -> close 4404.
# REFERENCES: FastAPI docs "WebSockets"; Starlette docs "WebSockets"; RFC 6455 close codes.
# =====================================================================================
"""WebSocket endpoint streaming run events."""

from __future__ import annotations

from fastapi import APIRouter, WebSocket

router = APIRouter(tags=["events"])


@router.websocket("/ws/runs/{run_id}")
async def run_events(websocket: WebSocket, run_id: str) -> None:
    """Replay past events for a run, then stream live ones."""
    raise NotImplementedError("Milestone M5")


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """WebSocket endpoint streaming run events."""
#
# from __future__ import annotations
#
# import asyncio
# from typing import Any
#
# from fastapi import APIRouter, WebSocket, WebSocketDisconnect
#
# from app.api import Services
# from app.workflow.models import Event, EventType
#
# router = APIRouter(tags=["events"])
# HEARTBEAT_S = 20.0
#
#
# def _to_json(event: Event) -> dict[str, Any]:
#     """The JSON shape the frontend expects (see frontend/src/lib/types.ts RunEvent)."""
#     return {
#         "seq": event.seq,
#         "run_id": event.run_id,
#         "step_id": event.step_id,
#         "type": event.type.value,
#         "payload": event.payload,
#         "ts": event.ts.isoformat(),
#     }
#
#
# # The "no gaps, no duplicates" recipe:
# #   1. SUBSCRIBE first (live events start queueing up)
# #   2. REPLAY everything already in the DB with seq > after
# #   3. drain the live queue, skipping anything with seq <= last sent
# # If we replayed first and subscribed second, an event published in between would be
# # lost. Subscribing first means it is in the queue (and maybe also in the replay -> the
# # seq check drops the duplicate).
# @router.websocket("/ws/runs/{run_id}")
# async def run_events(websocket: WebSocket, run_id: str, after: int = 0) -> None:
#     """Replay past events for a run, then stream live ones."""
#     services: Services = websocket.app.state.services
#     await websocket.accept()
#     if await asyncio.to_thread(services.runs.get_run, run_id) is None:
#         await websocket.close(code=4404)  # custom 4xxx code = "run not found"
#         return
#     with services.events.subscribe(run_id) as sub:
#         try:
#             last, finished = after, False
#             for event in await services.events.replay(run_id, after):
#                 await websocket.send_json(_to_json(event))
#                 last, finished = event.seq or last, event.type == EventType.run_finished
#             while not finished:
#                 if sub.overflowed:  # slow client: close; it reconnects and replays
#                     await websocket.close(code=1013)
#                     return
#                 try:
#                     event = await asyncio.wait_for(sub.get(), HEARTBEAT_S)
#                 except asyncio.TimeoutError:
#                     await websocket.send_json({"type": "ping"})  # keeps proxies happy
#                     continue
#                 if (event.seq or 0) <= last:
#                     continue
#                 await websocket.send_json(_to_json(event))
#                 last, finished = event.seq or last, event.type == EventType.run_finished
#             await websocket.close(code=1000)  # normal close: run is done
#         except WebSocketDisconnect:
#             return  # the client left; the run keeps going (never cancel because of this)
