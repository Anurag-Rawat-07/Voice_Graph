/*
 * =====================================================================================
 * frontend/tests/unit/StepInspector.test.tsx
 * PURPOSE: unit tests for StepInspector (src/components/StepInspector).
 * MILESTONE: M6.
 * LEARN FIRST: Vitest (describe/it/vi.mock), Testing Library queries by role/label, userEvent
 *   (ROADMAP M6, M9).
 * CONTENTS TO IMPLEMENT: turn each it.todo into a real test. Setup: render with fixture Step/StepRun.
 * EDGE CASES & SAFETY: never hit the network — mock src/lib/api.ts / src/lib/ws.ts.
 * REFERENCES: Vitest docs "Mocking"; Testing Library docs "Queries", "user-event".
 * =====================================================================================
 */
import { describe, it } from "vitest";
// TODO(M6): import { StepInspector } from "../../src/components/StepInspector";

describe("StepInspector", () => {
  it.todo("shows 'Select a step' when nothing is selected");
  it.todo("renders output JSON as text");
  it.todo("invalid JSON edit shows an error and does not call onEditArguments");
});

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { fireEvent, render, screen } from "@testing-library/react";
// import { describe, expect, it, vi } from "vitest";
// import { StepInspector } from "../../src/components/StepInspector";
// import type { StepRun } from "../../src/lib/types";
// import { makeStep } from "./fixtures";
//
// const run: StepRun = { run_id: "r", step_id: "a", status: "succeeded", attempt: 1, input: {},
//   output: { notes: ["<b>not html</b>"] }, error: null, duration_ms: 5 };
//
// describe("StepInspector", () => {
//   it("shows the output JSON as plain text", () => {
//     render(<StepInspector step={makeStep("a")} stepRun={run} editable={false} onEditArguments={vi.fn()} />);
//     expect(screen.getByText(/<b>not html<\/b>/)).toBeInTheDocument(); // literal text, not markup
//   });
//
//   it("invalid JSON shows an error and does not call the callback", () => {
//     const onEdit = vi.fn();
//     render(<StepInspector step={makeStep("a")} stepRun={null} editable onEditArguments={onEdit} />);
//     const box = screen.getByLabelText("Arguments");
//     fireEvent.change(box, { target: { value: "{not json" } });
//     fireEvent.blur(box);
//     expect(screen.getByRole("alert")).toHaveTextContent(/Invalid JSON/);
//     expect(onEdit).not.toHaveBeenCalled();
//   });
// });
