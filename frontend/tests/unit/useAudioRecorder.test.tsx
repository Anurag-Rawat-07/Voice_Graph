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

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { act, renderHook } from "@testing-library/react";
// import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
// import { useAudioRecorder } from "../../src/hooks/useAudioRecorder";
//
// // FakeMediaRecorder: just enough of the browser API for the hook (jsdom has none).
// class FakeMediaRecorder {
//   static isTypeSupported = (): boolean => true;
//   state: "inactive" | "recording" = "inactive";
//   mimeType = "audio/webm";
//   ondataavailable: ((e: { data: Blob }) => void) | null = null;
//   onstop: (() => void) | null = null;
//   start(): void { this.state = "recording"; }
//   stop(): void {
//     this.state = "inactive";
//     this.ondataavailable?.({ data: new Blob(["sound"]) });
//     this.onstop?.();
//   }
// }
// const stopTrack = vi.fn();
//
// function mockMic(result: "ok" | DOMException): void {
//   const getUserMedia = result === "ok"
//     ? vi.fn().mockResolvedValue({ getTracks: () => [{ stop: stopTrack }] })
//     : vi.fn().mockRejectedValue(result);
//   Object.defineProperty(navigator, "mediaDevices", { value: { getUserMedia }, configurable: true });
// }
//
// describe("useAudioRecorder", () => {
//   beforeEach(() => {
//     vi.stubGlobal("MediaRecorder", FakeMediaRecorder);
//     vi.useFakeTimers({ shouldAdvanceTime: true });
//   });
//   afterEach(() => {
//     vi.useRealTimers();
//     vi.unstubAllGlobals();
//   });
//
//   it("records and returns a Blob, then releases the microphone", async () => {
//     mockMic("ok");
//     const { result } = renderHook(() => useAudioRecorder());
//     await act(() => result.current.start());
//     expect(result.current.state).toBe("recording");
//     vi.advanceTimersByTime(500); // longer than the 300 ms "accidental tap" limit
//     let blob: Blob | null = null;
//     await act(async () => { blob = await result.current.stop(); });
//     expect(blob).not.toBeNull();
//     expect(stopTrack).toHaveBeenCalled();
//   });
//
//   it("a very short press returns null", async () => {
//     mockMic("ok");
//     const { result } = renderHook(() => useAudioRecorder());
//     await act(() => result.current.start());
//     let blob: Blob | null = new Blob();
//     await act(async () => { blob = await result.current.stop(); });
//     expect(blob).toBeNull();
//   });
//
//   it("permission denied sets the error", async () => {
//     mockMic(new DOMException("no", "NotAllowedError"));
//     const { result } = renderHook(() => useAudioRecorder());
//     await act(() => result.current.start());
//     expect(result.current.error).toBe("permission_denied");
//   });
// });
