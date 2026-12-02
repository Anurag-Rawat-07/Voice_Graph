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
