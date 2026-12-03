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

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { act, render, screen } from "@testing-library/react";
// import { describe, expect, it, vi } from "vitest";
// import { VoiceRecorder } from "../../src/components/VoiceRecorder";
// import * as recorderHook from "../../src/hooks/useAudioRecorder";
// import * as api from "../../src/lib/api";
//
// vi.mock("../../src/lib/api", () => ({ transcribe: vi.fn() }));
// vi.mock("../../src/hooks/useAudioRecorder", () => ({ useAudioRecorder: vi.fn() }));
//
// function fakeRecorder(overrides: Partial<recorderHook.AudioRecorder> = {}): recorderHook.AudioRecorder {
//   return { state: "idle", error: null, elapsedMs: 0, start: vi.fn(async () => undefined),
//     stop: vi.fn(async () => new Blob(["x"])), cancel: vi.fn(), ...overrides };
// }
//
// describe("VoiceRecorder", () => {
//   it("Space starts and stops recording, then reports the transcript", async () => {
//     const rec = fakeRecorder();
//     vi.mocked(recorderHook.useAudioRecorder).mockReturnValue(rec);
//     vi.mocked(api.transcribe).mockResolvedValue({ text: "hello", language: "en", duration_s: 1, warnings: [] });
//     const onTranscript = vi.fn();
//     render(<VoiceRecorder onTranscript={onTranscript} />);
//     await act(async () => {
//       window.dispatchEvent(new KeyboardEvent("keydown", { code: "Space" }));
//       window.dispatchEvent(new KeyboardEvent("keyup", { code: "Space" }));
//     });
//     expect(rec.start).toHaveBeenCalled();
//     expect(onTranscript).toHaveBeenCalledWith(expect.objectContaining({ text: "hello" }));
//   });
//
//   it("shows a helpful permission error", () => {
//     vi.mocked(recorderHook.useAudioRecorder).mockReturnValue(fakeRecorder({ state: "error", error: "permission_denied" }));
//     render(<VoiceRecorder onTranscript={vi.fn()} />);
//     expect(screen.getByText(/Microphone access was blocked/)).toBeInTheDocument();
//   });
// });
