/*
 * =====================================================================================
 * frontend/tests/unit/useRunEvents.test.tsx
 * PURPOSE: unit tests for useRunEvents (src/hooks/useRunEvents).
 * MILESTONE: M6.
 * LEARN FIRST: Vitest (describe/it/vi.mock), Testing Library queries by role/label, userEvent
 *   (ROADMAP M6, M9).
 * CONTENTS TO IMPLEMENT: turn each it.todo into a real test. Setup: pure reducer tests + vi.mock('../../src/lib/ws').
 * EDGE CASES & SAFETY: never hit the network — mock src/lib/api.ts / src/lib/ws.ts.
 * REFERENCES: Vitest docs "Mocking"; Testing Library docs "Queries", "user-event".
 * =====================================================================================
 */
import { describe, it } from "vitest";
// TODO(M6): import { runEventsReducer } from "../../src/hooks/useRunEvents";

describe("useRunEvents", () => {
  it.todo("step_status updates nodeStates for that step");
  it.todo("ignores events with seq <= lastSeq (dedupe on replay)");
  it.todo("approval_requested adds and approval_decided removes a pending approval");
  it.todo("run_finished sets runStatus");
  it.todo("closes the socket on unmount");
});

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { renderHook } from "@testing-library/react";
// import { describe, expect, it, vi } from "vitest";
// import { initialRunState, runEventsReducer, useRunEvents } from "../../src/hooks/useRunEvents";
// import { ev } from "./fixtures";
//
// // vi.mock replaces the real module for this test file: no WebSocket is ever opened.
// const close = vi.fn();
// vi.mock("../../src/lib/ws", () => ({ connectRunEvents: vi.fn(() => ({ close })) }));
//
// describe("useRunEvents", () => {
//   it("step_status updates nodeStates for that step", () => {
//     const s = runEventsReducer(initialRunState(["a"]), ev("step_status", { status: "running", attempt: 1 }, "a"));
//     expect(s.nodeStates.a?.status).toBe("running");
//   });
//
//   it("ignores events with seq <= lastSeq (dedupe on replay)", () => {
//     const e = ev("step_status", { status: "succeeded", attempt: 1 }, "a");
//     const once = runEventsReducer(initialRunState(["a"]), e);
//     expect(runEventsReducer(once, e)).toBe(once);
//   });
//
//   it("approval_requested adds and approval_decided removes a pending approval", () => {
//     let s = runEventsReducer(initialRunState(["d"]), ev("approval_requested", { risk: "destructive", tool: "delete_note", server: "notes", arguments_preview: "{}" }, "d"));
//     expect(s.pendingApprovals).toEqual(["d"]);
//     s = runEventsReducer(s, ev("approval_decided", { approved: true, reason: "user" }, "d"));
//     expect(s.pendingApprovals).toEqual([]);
//   });
//
//   it("run_finished sets runStatus", () => {
//     const s = runEventsReducer(initialRunState([]), ev("run_finished", { status: "failed" }));
//     expect(s.runStatus).toBe("failed");
//   });
//
//   it("closes the socket on unmount", () => {
//     const { unmount } = renderHook(() => useRunEvents("r1", ["a"]));
//     unmount();
//     expect(close).toHaveBeenCalled();
//   });
// });
