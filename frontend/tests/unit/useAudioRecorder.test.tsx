/*
 * =====================================================================================
 * frontend/tests/unit/useAudioRecorder.test.tsx
 * PURPOSE: unit tests for useAudioRecorder (src/hooks/useAudioRecorder).
 * MILESTONE: M2.
 * LEARN FIRST: Vitest (describe/it/vi.mock), Testing Library queries by role/label, userEvent
 *   (ROADMAP M2, M9).
 * CONTENTS TO IMPLEMENT: turn each it.todo into a real test. Setup: fake MediaRecorder class + vi.fn getUserMedia; renderHook.
 * EDGE CASES & SAFETY: never hit the network — mock src/lib/api.ts / src/lib/ws.ts.
 * REFERENCES: Vitest docs "Mocking"; Testing Library docs "Queries", "user-event".
 * =====================================================================================
 */
import { describe, it } from "vitest";
// TODO(M2): import { useAudioRecorder } from "../../src/hooks/useAudioRecorder";

describe("useAudioRecorder", () => {
  it.todo("starts recording and returns a Blob on stop");
  it.todo("maps NotAllowedError to 'permission_denied'");
  it.todo("stops all media tracks on stop and on unmount");
  it.todo("auto-stops at maxDurationMs");
  it.todo("ignores start() while already recording");
});
