/*
 * ====================================================================================
 * frontend/tests/unit/fixtures.ts
 * PURPOSE: shared test data (steps, workflows, events) for the unit tests.
 * MILESTONE: M6.
 * LEARN FIRST: Vitest basics.
 * CONTENTS TO IMPLEMENT: the helpers in the reference block below.
 * EDGE CASES & SAFETY: test data only, no network.
 * TESTS: used by the other tests in this folder.
 * REFERENCES: Vitest docs.
 * ====================================================================================
 */
export {};

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import type { RunEvent, Step, StepViewState, Workflow } from "../../src/lib/types";
//
// // Shared test data (keep tests short and readable).
// export function makeStep(id: string, deps: string[] = [], extra: Partial<Step> = {}): Step {
//   return {
//     id, name: id, server: "notes", tool: "list_notes", arguments: {}, depends_on: deps,
//     risk: "read", requires_approval: false,
//     retry_policy: { max_attempts: 1, backoff_s: 1, retry_on: ["timeout", "transient"] },
//     timeout_s: 30, ...extra,
//   };
// }
//
// export const diamond: Workflow = {
//   id: "wf1", title: "Diamond", transcript: "", created_at: "2026-01-01T00:00:00Z",
//   steps: [makeStep("a"), makeStep("b", ["a"]), makeStep("c", ["a"]), makeStep("d", ["b", "c"])],
// };
//
// export const view = (status: StepViewState["status"], extra: Partial<StepViewState> = {}): StepViewState => ({
//   status, attempt: 1, durationMs: null, error: null, outputPreview: null, ...extra,
// });
//
// let seq = 0;
// export function ev<T extends RunEvent["type"]>(type: T, payload: Extract<RunEvent, { type: T }>["payload"], stepId: string | null = null): RunEvent {
//   seq += 1;
//   return { seq, run_id: "r1", step_id: stepId, ts: "", type, payload } as RunEvent;
// }
