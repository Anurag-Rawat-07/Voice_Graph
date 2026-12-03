/*
 * =====================================================================================
 * frontend/tests/unit/StepNode.test.tsx
 * PURPOSE: unit tests for StepNode (src/components/StepNode).
 * MILESTONE: M6.
 * LEARN FIRST: Vitest (describe/it/vi.mock), Testing Library queries by role/label, userEvent
 *   (ROADMAP M6, M9).
 * CONTENTS TO IMPLEMENT: turn each it.todo into a real test. Setup: render inside ReactFlowProvider.
 * EDGE CASES & SAFETY: never hit the network — mock src/lib/api.ts / src/lib/ws.ts.
 * REFERENCES: Vitest docs "Mocking"; Testing Library docs "Queries", "user-event".
 * =====================================================================================
 */
import { describe, it } from "vitest";
// TODO(M6): import { StepNode } from "../../src/components/StepNode";

describe("StepNode", () => {
  it.todo("every status renders a text label (not only colour)");
  it.todo("destructive risk badge is visible");
  it.todo("formats duration as seconds");
  it.todo("shows attempt number only when > 1");
});

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { render, screen } from "@testing-library/react";
// import { describe, expect, it } from "vitest";
// import { formatDuration, StepNodeView, STATUS_STYLES } from "../../src/components/StepNode";
// import type { StepStatus } from "../../src/lib/types";
// import { makeStep, view } from "./fixtures";
//
// describe("StepNode", () => {
//   it.each(Object.keys(STATUS_STYLES) as StepStatus[])("status %s renders its text label", (status) => {
//     render(<StepNodeView step={makeStep("a")} view={view(status)} selected={false} />);
//     expect(screen.getByText(STATUS_STYLES[status].label)).toBeInTheDocument();
//   });
//
//   it("destructive badge is visible", () => {
//     render(<StepNodeView step={makeStep("d", [], { risk: "destructive" })} view={view("pending")} selected={false} />);
//     expect(screen.getByText("destructive")).toBeInTheDocument();
//   });
//
//   it("formats durations", () => {
//     expect(formatDuration(1234)).toBe("1.2 s");
//     expect(formatDuration(80)).toBe("80 ms");
//   });
// });
