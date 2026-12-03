/*
 * =====================================================================================
 * frontend/src/hooks/useAudioRecorder.ts
 * PURPOSE: push-to-talk recording with MediaRecorder: request the mic, record webm/opus while
 *   the key/button is held, stop on release or at a max duration, return the audio Blob, and
 *   expose clear, accessible error states.
 * MILESTONE: M2.
 * LEARN FIRST: navigator.mediaDevices.getUserMedia, MediaRecorder (start/stop/dataavailable),
 *   MediaRecorder.isTypeSupported, permission errors (NotAllowedError, NotFoundError), cleaning
 *   up MediaStream tracks, React refs and effects cleanup (ROADMAP M2).
 *
 * CONTENTS TO IMPLEMENT:
 *   type RecorderState = "idle" | "requesting" | "recording" | "processing" | "error"
 *   type RecorderError = "permission_denied" | "no_microphone" | "unsupported" | "too_long" |
 *     "unknown"
 *   function useAudioRecorder(opts?: { maxDurationMs?: number (default 30_000);
 *                                     mimeType?: string }): {
 *     state; error: RecorderError | null; elapsedMs: number;
 *     start(): Promise<void>; stop(): Promise<Blob | null>; cancel(): void }
 *     - pick the first supported of ["audio/webm;codecs=opus", "audio/webm", "audio/ogg"]
 *     - collect chunks on dataavailable; on stop build Blob with the chosen type
 *     - auto-stop at maxDurationMs (set error "too_long" only if nothing recorded)
 *     - ALWAYS stop all tracks after stop/cancel/unmount (mic indicator turns off)
 *     - ignore start() while already recording (key repeat when holding Space)
 *
 * EDGE CASES & SAFETY: secure context required (https or localhost); very short presses
 *   (< 300 ms) return null instead of uploading noise; client-side size check vs MAX_AUDIO_MB
 *   (server checks again).
 * TESTS: tests/unit/useAudioRecorder.test.tsx with a fake MediaRecorder + getUserMedia mock.
 * REFERENCES: MDN "MediaStream Recording API", "MediaDevices.getUserMedia()",
 *   "MediaRecorder.isTypeSupported()"; React docs "Synchronizing with Effects".
 * =====================================================================================
 */

export type RecorderState = "idle" | "requesting" | "recording" | "processing" | "error";

export type RecorderError =
  | "permission_denied"
  | "no_microphone"
  | "unsupported"
  | "too_long"
  | "unknown";

export interface AudioRecorderOptions {
  maxDurationMs?: number;
  mimeType?: string;
}

export interface AudioRecorder {
  state: RecorderState;
  error: RecorderError | null;
  elapsedMs: number;
  start: () => Promise<void>;
  stop: () => Promise<Blob | null>;
  cancel: () => void;
}

export function useAudioRecorder(_options: AudioRecorderOptions = {}): AudioRecorder {
  // TODO(M2): implement with MediaRecorder; placeholder keeps the UI compiling
  return {
    state: "idle",
    error: null,
    elapsedMs: 0,
    start: async () => undefined,
    stop: async () => null,
    cancel: () => undefined,
  };
}

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { useCallback, useEffect, useRef, useState } from "react";
//
// export type RecorderState = "idle" | "requesting" | "recording" | "processing" | "error";
//
// export type RecorderError =
//   | "permission_denied"
//   | "no_microphone"
//   | "unsupported"
//   | "too_long"
//   | "unknown";
//
// export interface AudioRecorderOptions {
//   maxDurationMs?: number;
//   mimeType?: string;
// }
//
// export interface AudioRecorder {
//   state: RecorderState;
//   error: RecorderError | null;
//   elapsedMs: number;
//   start: () => Promise<void>;
//   stop: () => Promise<Blob | null>;
//   cancel: () => void;
// }
//
// const MIME_CANDIDATES = ["audio/webm;codecs=opus", "audio/webm", "audio/ogg"];
// const MIN_DURATION_MS = 300; // shorter presses are accidental taps -> no upload
//
// /** First container format this browser can record, or "" (browser default). */
// function pickMimeType(preferred?: string): string {
//   const all = preferred ? [preferred, ...MIME_CANDIDATES] : MIME_CANDIDATES;
//   return all.find((t) => MediaRecorder.isTypeSupported(t)) ?? "";
// }
//
// /** Map getUserMedia errors (DOMException names) to our small error vocabulary. */
// function toRecorderError(err: unknown): RecorderError {
//   const name = err instanceof DOMException ? err.name : "";
//   if (name === "NotAllowedError" || name === "SecurityError") return "permission_denied";
//   if (name === "NotFoundError") return "no_microphone";
//   return "unknown";
// }
//
// // useAudioRecorder: wraps the browser MediaRecorder API in a React hook.
// // Refs (useRef) hold things that must survive re-renders but should NOT cause one:
// // the recorder, the mic stream, the recorded chunks and timers.
// export function useAudioRecorder(options: AudioRecorderOptions = {}): AudioRecorder {
//   const maxDurationMs = options.maxDurationMs ?? 30_000;
//   const [state, setState] = useState<RecorderState>("idle");
//   const [error, setError] = useState<RecorderError | null>(null);
//   const [elapsedMs, setElapsedMs] = useState(0);
//   const recorder = useRef<MediaRecorder | null>(null);
//   const stream = useRef<MediaStream | null>(null);
//   const chunks = useRef<Blob[]>([]);
//   const startedAt = useRef(0);
//   const ticker = useRef<ReturnType<typeof setInterval> | undefined>(undefined);
//
//   // releaseMic: ALWAYS stop the tracks, otherwise the browser's "mic in use" dot stays on.
//   const releaseMic = useCallback(() => {
//     clearInterval(ticker.current);
//     stream.current?.getTracks().forEach((t) => t.stop());
//     stream.current = null;
//     recorder.current = null;
//   }, []);
//
//   useEffect(() => releaseMic, [releaseMic]); // cleanup on unmount
//
//   const stop = useCallback(async (): Promise<Blob | null> => {
//     const rec = recorder.current;
//     if (!rec || rec.state === "inactive") return null;
//     setState("processing");
//     // MediaRecorder.stop() is async: the last chunk arrives, then "stop" fires.
//     const blob = await new Promise<Blob>((resolve) => {
//       rec.onstop = () => resolve(new Blob(chunks.current, { type: rec.mimeType || "audio/webm" }));
//       rec.stop();
//     });
//     const duration = Date.now() - startedAt.current;
//     releaseMic();
//     setState("idle");
//     return duration < MIN_DURATION_MS || blob.size === 0 ? null : blob;
//   }, [releaseMic]);
//
//   const start = useCallback(async (): Promise<void> => {
//     if (recorder.current) return; // key repeat while holding Space -> ignore
//     if (typeof MediaRecorder === "undefined" || !navigator.mediaDevices) {
//       setError("unsupported");
//       setState("error");
//       return;
//     }
//     setError(null);
//     setState("requesting");
//     try {
//       stream.current = await navigator.mediaDevices.getUserMedia({ audio: true });
//     } catch (err) {
//       setError(toRecorderError(err));
//       setState("error");
//       return;
//     }
//     const mimeType = pickMimeType(options.mimeType);
//     const rec = new MediaRecorder(stream.current, mimeType ? { mimeType } : undefined);
//     chunks.current = [];
//     rec.ondataavailable = (e: BlobEvent) => {
//       if (e.data.size > 0) chunks.current.push(e.data);
//     };
//     recorder.current = rec;
//     startedAt.current = Date.now();
//     rec.start(250); // deliver a chunk every 250 ms
//     setElapsedMs(0);
//     setState("recording");
//     ticker.current = setInterval(() => {
//       const ms = Date.now() - startedAt.current;
//       setElapsedMs(ms);
//       if (ms >= maxDurationMs) void stop(); // auto-stop at the limit
//     }, 200);
//   }, [maxDurationMs, options.mimeType, stop]);
//
//   const cancel = useCallback(() => {
//     const rec = recorder.current;
//     if (rec && rec.state !== "inactive") {
//       rec.onstop = null; // throw the audio away
//       rec.stop();
//     }
//     releaseMic();
//     setState("idle");
//   }, [releaseMic]);
//
//   return { state, error, elapsedMs, start, stop, cancel };
// }
