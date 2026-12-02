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
