/*
 * =====================================================================================
 * frontend/src/lib/ws.ts
 * PURPOSE: WebSocket client for /ws/runs/{run_id} with automatic reconnect (exponential
 *   backoff + jitter) that resumes from the last received event `seq` (?after=seq), so no event
 *   is lost or duplicated.
 * MILESTONE: M6.
 * LEARN FIRST: WebSocket API lifecycle (open/message/close/error), close codes, backoff,
 *   idempotent event handling (ROADMAP M6).
 *
 * CONTENTS TO IMPLEMENT:
 *   interface RunSocketOptions { onEvent(e: RunEvent): void; onStatus?(s: SocketStatus): void;
 *     maxRetries?: number }
 *   type SocketStatus = "connecting" | "open" | "reconnecting" | "closed"
 *   function connectRunEvents(runId: string, opts: RunSocketOptions): { close(): void }
 *     - URL from VITE_API_BASE_URL (http->ws, https->wss)
 *     - track lastSeq; ignore events with seq <= lastSeq (dedupe on replay)
 *     - JSON.parse in try/catch; validate shape with a type guard (drop bad messages)
 *     - on close 1000 (run finished) -> do not reconnect; on 4404 -> closed with error;
 *       otherwise reconnect with delay min(10s, 0.5s * 2^n) * random(0.5..1.5)
 *     - close() stops reconnecting
 *
 * EDGE CASES & SAFETY: payloads are untrusted — never eval or inject as HTML; cap retries;
 *   clean up timers on close to avoid leaks in React StrictMode double-mount.
 * TESTS: tests/unit/ws.test.ts (optional) with a fake WebSocket class; useRunEvents tests.
 * REFERENCES: MDN "WebSocket", "CloseEvent.code"; AWS Architecture Blog "Exponential Backoff
 *   And Jitter".
 * =====================================================================================
 */
import type { RunEvent } from "./types";

export type SocketStatus = "connecting" | "open" | "reconnecting" | "closed";

export interface RunSocketOptions {
  onEvent: (event: RunEvent) => void;
  onStatus?: (status: SocketStatus) => void;
  maxRetries?: number;
}

export interface RunSocket {
  close: () => void;
}

export function connectRunEvents(_runId: string, _options: RunSocketOptions): RunSocket {
  // TODO(M6): open WebSocket, dedupe by seq, reconnect with backoff
  return { close: () => undefined };
}
