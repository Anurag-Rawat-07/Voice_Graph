/*
 * =====================================================================================
 * frontend/tests/unit/WorkflowGraph.test.tsx
 * PURPOSE: unit tests for WorkflowGraph (src/components/WorkflowGraph).
 * MILESTONE: M6.
 * LEARN FIRST: Vitest (describe/it/vi.mock), Testing Library queries by role/label, userEvent
 *   (ROADMAP M6, M9).
 * CONTENTS TO IMPLEMENT: turn each it.todo into a real test. Setup: ResizeObserver polyfill for React Flow in jsdom.
 * EDGE CASES & SAFETY: never hit the network — mock src/lib/api.ts / src/lib/ws.ts.
 * REFERENCES: Vitest docs "Mocking"; Testing Library docs "Queries", "user-event".
 * =====================================================================================
 */
import { describe, it } from "vitest";
// TODO(M6): import { WorkflowGraph } from "../../src/components/WorkflowGraph";

describe("WorkflowGraph", () => {
  it.todo("layout() of a diamond gives 4 nodes and 4 edges with the middle pair on one rank");
  it.todo("clicking a node calls onSelect with its step id");
  it.todo("shows an empty state for a workflow without steps");
});

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { describe, expect, it } from "vitest";
// import { layout } from "../../src/components/WorkflowGraph";
// import { diamond } from "./fixtures";
//
// // Only the pure layout() is unit tested: rendering React Flow in jsdom needs
// // ResizeObserver/DOMMatrix mocks; the e2e test covers the rendered graph.
// describe("WorkflowGraph layout", () => {
//   it("diamond gives 4 positions and 4 edges", () => {
//     const { positions, edges } = layout(diamond);
//     expect(Object.keys(positions)).toHaveLength(4);
//     expect(edges).toHaveLength(4);
//   });
//
//   it("parallel middle steps share the same y and sit below a", () => {
//     const { positions } = layout(diamond);
//     expect(positions.b?.y).toBe(positions.c?.y);
//     expect(positions.b!.y).toBeGreaterThan(positions.a!.y);
//   });
// });
