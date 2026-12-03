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

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import type { RunEvent } from "./types";
//
// export type SocketStatus = "connecting" | "open" | "reconnecting" | "closed";
//
// export interface RunSocketOptions {
//   onEvent: (event: RunEvent) => void;
//   onStatus?: (status: SocketStatus) => void;
//   maxRetries?: number;
// }
//
// export interface RunSocket {
//   close: () => void;
// }
//
// const EVENT_TYPES = new Set([
//   "run_started",
//   "run_finished",
//   "step_status",
//   "step_log",
//   "approval_requested",
//   "approval_decided",
// ]);
//
// // isRunEvent: a "type guard". Messages from the network are `unknown`; this function
// // checks the shape at runtime and, if it returns true, TypeScript treats the value as a
// // RunEvent afterwards. Bad messages (and heartbeat pings) are simply dropped.
// export function isRunEvent(value: unknown): value is RunEvent {
//   if (typeof value !== "object" || value === null) return false;
//   const v = value as Record<string, unknown>;
//   return (
//     typeof v.seq === "number" &&
//     typeof v.run_id === "string" &&
//     typeof v.type === "string" &&
//     EVENT_TYPES.has(v.type) &&
//     typeof v.payload === "object"
//   );
// }
//
// /** http://host -> ws://host, https -> wss. Same origin when VITE_API_BASE_URL is unset. */
// function wsUrl(runId: string, after: number): string {
//   const base: string = import.meta.env.VITE_API_BASE_URL || window.location.origin;
//   return `${base.replace(/^http/, "ws")}/ws/runs/${runId}?after=${after}`;
// }
//
// // connectRunEvents: a WebSocket that reconnects by itself.
// //  - lastSeq remembers the newest event; on reconnect we ask the server for events
// //    `after` it (replay) and also drop anything <= lastSeq (dedupe).
// //  - close code 1000 = run finished normally -> do not reconnect.
// //  - close code 4404 = run not found -> give up.
// //  - anything else -> retry with exponential backoff + jitter, up to maxRetries.
// export function connectRunEvents(runId: string, options: RunSocketOptions): RunSocket {
//   const maxRetries = options.maxRetries ?? 8;
//   let lastSeq = 0;
//   let retries = 0;
//   let stopped = false;
//   let socket: WebSocket | null = null;
//   let timer: ReturnType<typeof setTimeout> | undefined;
//
//   const open = (): void => {
//     options.onStatus?.(retries === 0 ? "connecting" : "reconnecting");
//     socket = new WebSocket(wsUrl(runId, lastSeq));
//     socket.onopen = () => {
//       retries = 0;
//       options.onStatus?.("open");
//     };
//     socket.onmessage = (message: MessageEvent<string>) => {
//       let data: unknown;
//       try {
//         data = JSON.parse(message.data);
//       } catch {
//         return;
//       }
//       if (!isRunEvent(data) || data.seq <= lastSeq) return;
//       lastSeq = data.seq;
//       options.onEvent(data);
//     };
//     socket.onclose = (event: CloseEvent) => {
//       if (stopped || event.code === 1000 || event.code === 4404 || retries >= maxRetries) {
//         options.onStatus?.("closed");
//         return;
//       }
//       const delay = Math.min(10_000, 500 * 2 ** retries) * (0.5 + Math.random());
//       retries += 1;
//       timer = setTimeout(open, delay);
//     };
//   };
//
//   open();
//   return {
//     close: () => {
//       stopped = true; // must be set BEFORE socket.close() so onclose does not reconnect
//       clearTimeout(timer);
//       socket?.close();
//     },
//   };
// }
