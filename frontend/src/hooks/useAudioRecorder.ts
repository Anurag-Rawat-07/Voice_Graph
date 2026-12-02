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
