/*
 * =====================================================================================
 * frontend/src/components/VoiceRecorder.tsx
 * PURPOSE: the push-to-talk control. Hold the button (pointer) or hold Space (when the page or
 *   button is focused) to record, release to stop and upload; shows recording time, state and
 *   friendly permission errors.
 * MILESTONE: M2.
 * LEARN FIRST: pointer events (pointerdown/up/leave/cancel), keyboard events and key repeat,
 *   aria-pressed, aria-live, focus management (ROADMAP M2).
 *
 * CONTENTS TO IMPLEMENT:
 *   props: { onTranscript(text: string): void; disabled?: boolean }
 *   - uses useAudioRecorder(); on stop -> api.transcribe(blob) via a callback prop or small
 *     hook (no fetch here) -> onTranscript(result.text)
 *   - <button aria-pressed={recording} aria-label="Hold to talk">, big hit area
 *   - Space keydown (ignore e.repeat) starts, keyup stops — not when typing in a textarea
 *   - Escape cancels the recording
 *   - status text in an aria-live="polite" region: "Listening… 3s", "Transcribing…",
 *     error messages ("Microphone access was blocked — allow it in the browser's site settings")
 *   - visual: pulsing dot while recording (respect prefers-reduced-motion)
 *
 * EDGE CASES & SAFETY: pointer leaving the button while held = stop; double start ignored;
 *   disabled while transcribing; never auto-record without a user gesture.
 * TESTS: tests/unit/VoiceRecorder.test.tsx — keyboard Space start/stop, error message rendered,
 *   onTranscript called with mocked api.
 * REFERENCES: MDN "Pointer events", "KeyboardEvent.repeat"; WAI-ARIA APG "Button Pattern"
 *   (toggle buttons, aria-pressed).
 * =====================================================================================
 */
import type { ReactElement } from "react";

export interface VoiceRecorderProps {
  onTranscript: (text: string) => void;
  disabled?: boolean;
}

export function VoiceRecorder(_props: VoiceRecorderProps): ReactElement {
  // TODO(M2): push-to-talk with useAudioRecorder + api.transcribe
  return (
    <button type="button" aria-label="Hold to talk" disabled>
      Hold to talk (TODO M2)
    </button>
  );
}

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { useEffect, useState, type ReactElement } from "react";
// import { useAudioRecorder, type RecorderError } from "../hooks/useAudioRecorder";
// import { transcribe } from "../lib/api";
// import type { TranscriptionResult } from "../lib/types";
//
// export interface VoiceRecorderProps {
//   onTranscript: (result: TranscriptionResult) => void;
//   disabled?: boolean;
// }
//
// const ERROR_TEXT: Record<RecorderError, string> = {
//   permission_denied: "Microphone access was blocked — allow it in the browser's site settings.",
//   no_microphone: "No microphone was found.",
//   unsupported: "This browser cannot record audio (use a recent Chrome, Firefox or Safari over https/localhost).",
//   too_long: "The recording was too long.",
//   unknown: "Recording failed. Please try again.",
// };
//
// /** True when the keyboard focus is in a text field (Space must type a space there). */
// function typingInField(target: EventTarget | null): boolean {
//   return target instanceof HTMLElement && (target.tagName === "TEXTAREA" || target.tagName === "INPUT" || target.isContentEditable);
// }
//
// // VoiceRecorder: push-to-talk. Hold the button (mouse/touch/pen) or hold Space.
// // Release -> stop -> upload -> onTranscript(...). Escape cancels without uploading.
// export function VoiceRecorder({ onTranscript, disabled = false }: VoiceRecorderProps): ReactElement {
//   const recorder = useAudioRecorder();
//   const [uploading, setUploading] = useState(false);
//   const [uploadError, setUploadError] = useState<string | null>(null);
//   const recording = recorder.state === "recording";
//   const blocked = disabled || uploading;
//
//   const finish = async (): Promise<void> => {
//     const blob = await recorder.stop();
//     if (!blob) return; // too short: ignore silently
//     setUploading(true);
//     setUploadError(null);
//     try {
//       onTranscript(await transcribe(blob));
//     } catch (err) {
//       setUploadError(String(err instanceof Error ? err.message : err));
//     } finally {
//       setUploading(false);
//     }
//   };
//
//   useEffect(() => {
//     const down = (e: KeyboardEvent): void => {
//       if (e.code === "Space" && !e.repeat && !blocked && !typingInField(e.target)) {
//         e.preventDefault();
//         void recorder.start();
//       } else if (e.key === "Escape") recorder.cancel();
//     };
//     const up = (e: KeyboardEvent): void => {
//       if (e.code === "Space" && !typingInField(e.target)) void finish();
//     };
//     window.addEventListener("keydown", down);
//     window.addEventListener("keyup", up);
//     return () => {
//       window.removeEventListener("keydown", down);
//       window.removeEventListener("keyup", up);
//     };
//   }); // re-subscribe every render so the handlers see current state (simple, cheap)
//
//   const status = uploading
//     ? "Transcribing…"
//     : recording
//       ? `Listening… ${Math.floor(recorder.elapsedMs / 1000)}s`
//       : recorder.error
//         ? ERROR_TEXT[recorder.error]
//         : (uploadError ?? "Hold the button or the Space bar and speak.");
//
//   return (
//     <div className="space-y-2">
//       <button
//         type="button"
//         aria-label="Hold to talk"
//         aria-pressed={recording}
//         disabled={blocked}
//         onPointerDown={() => void recorder.start()}
//         onPointerUp={() => void finish()}
//         onPointerLeave={() => recording && void finish()}
//         className={`h-24 w-24 rounded-full text-white ${recording ? "bg-red-600 motion-safe:animate-pulse" : "bg-indigo-600"} disabled:opacity-50`}
//       >
//         {recording ? "● Recording" : "Hold to talk"}
//       </button>
//       <p aria-live="polite" className="text-sm">{status}</p>
//     </div>
//   );
// }
