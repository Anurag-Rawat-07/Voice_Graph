/*
 * =====================================================================================
 * frontend/tests/unit/useWorkflow.test.tsx
 * PURPOSE: unit tests for useWorkflow (src/hooks/useWorkflow).
 * MILESTONE: M3.
 * LEARN FIRST: Vitest (describe/it/vi.mock), Testing Library queries by role/label, userEvent
 *   (ROADMAP M3, M9).
 * CONTENTS TO IMPLEMENT: turn each it.todo into a real test. Setup: vi.mock('../../src/lib/api'); renderHook + act.
 * EDGE CASES & SAFETY: never hit the network — mock src/lib/api.ts / src/lib/ws.ts.
 * REFERENCES: Vitest docs "Mocking"; Testing Library docs "Queries", "user-event".
 * =====================================================================================
 */
import { describe, it } from "vitest";
// TODO(M3): import { useWorkflow } from "../../src/hooks/useWorkflow";

describe("useWorkflow", () => {
  it.todo("plan() stores the returned workflow and clears busy");
  it.todo("plan() error exposes the API detail message");
  it.todo("ignores a stale plan response superseded by a newer one");
  it.todo("run() saves dirty edits before startRun");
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
// import { beforeEach, describe, expect, it, vi } from "vitest";
// import { useWorkflow } from "../../src/hooks/useWorkflow";
// import * as api from "../../src/lib/api";
// import { diamond } from "./fixtures";
//
// vi.mock("../../src/lib/api", async (importOriginal) => {
//   const real = await importOriginal<typeof api>();
//   return { ...real, planWorkflow: vi.fn(), updateWorkflow: vi.fn(), startRun: vi.fn() };
// });
// const mocked = vi.mocked(api);
//
// describe("useWorkflow", () => {
//   beforeEach(() => vi.resetAllMocks());
//
//   it("plan success stores the workflow", async () => {
//     mocked.planWorkflow.mockResolvedValue(diamond);
//     const { result } = renderHook(() => useWorkflow());
//     await act(() => result.current.plan("do things"));
//     expect(result.current.workflow?.id).toBe("wf1");
//   });
//
//   it("plan error shows the API detail", async () => {
//     mocked.planWorkflow.mockRejectedValue(new api.ApiRequestError(422, "planner output stayed invalid"));
//     const { result } = renderHook(() => useWorkflow());
//     await act(() => result.current.plan("x"));
//     expect(result.current.error).toBe("planner output stayed invalid");
//   });
//
//   it("ignores a stale response from a superseded plan", async () => {
//     let resolveFirst: (wf: typeof diamond) => void = () => undefined;
//     mocked.planWorkflow
//       .mockReturnValueOnce(new Promise((r) => { resolveFirst = r; }))
//       .mockResolvedValueOnce({ ...diamond, id: "newer" });
//     const { result } = renderHook(() => useWorkflow());
//     await act(async () => {
//       const first = result.current.plan("first");
//       await result.current.plan("second");
//       resolveFirst({ ...diamond, id: "older" });
//       await first;
//     });
//     expect(result.current.workflow?.id).toBe("newer");
//   });
//
//   it("run saves dirty edits first", async () => {
//     mocked.planWorkflow.mockResolvedValue(diamond);
//     mocked.updateWorkflow.mockResolvedValue(diamond);
//     mocked.startRun.mockResolvedValue({ run_id: "r1" });
//     const { result } = renderHook(() => useWorkflow());
//     await act(() => result.current.plan("x"));
//     act(() => result.current.editStep("a", { name: "renamed" }));
//     await act(() => result.current.run());
//     expect(mocked.updateWorkflow).toHaveBeenCalledBefore(mocked.startRun);
//     expect(result.current.runId).toBe("r1");
//   });
// });
