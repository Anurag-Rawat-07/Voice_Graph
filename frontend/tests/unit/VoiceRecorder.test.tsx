/*
 * =====================================================================================
 * frontend/tests/unit/VoiceRecorder.test.tsx
 * PURPOSE: unit tests for VoiceRecorder (src/components/VoiceRecorder).
 * MILESTONE: M2.
 * LEARN FIRST: Vitest (describe/it/vi.mock), Testing Library queries by role/label, userEvent
 *   (ROADMAP M2, M9).
 * CONTENTS TO IMPLEMENT: turn each it.todo into a real test. Setup: mock useAudioRecorder + lib/api; userEvent keyboard.
 * EDGE CASES & SAFETY: never hit the network — mock src/lib/api.ts / src/lib/ws.ts.
 * REFERENCES: Vitest docs "Mocking"; Testing Library docs "Queries", "user-event".
 * =====================================================================================
 */
import { describe, it } from "vitest";
// TODO(M2): import { VoiceRecorder } from "../../src/components/VoiceRecorder";

describe("VoiceRecorder", () => {
  it.todo("holding Space starts and releasing stops recording");
  it.todo("shows a friendly message when microphone permission is denied");
  it.todo("calls onTranscript with the transcribed text");
  it.todo("button has an accessible name and aria-pressed");
});
