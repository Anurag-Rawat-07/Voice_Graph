/*
 * =====================================================================================
 * frontend/tests/unit/TranscriptPanel.test.tsx
 * PURPOSE: unit tests for TranscriptPanel (src/components/TranscriptPanel).
 * MILESTONE: M2.
 * LEARN FIRST: Vitest (describe/it/vi.mock), Testing Library queries by role/label, userEvent
 *   (ROADMAP M2, M9).
 * CONTENTS TO IMPLEMENT: turn each it.todo into a real test. Setup: render with props; userEvent.type.
 * EDGE CASES & SAFETY: never hit the network — mock src/lib/api.ts / src/lib/ws.ts.
 * REFERENCES: Vitest docs "Mocking"; Testing Library docs "Queries", "user-event".
 * =====================================================================================
 */
import { describe, it } from "vitest";
// TODO(M2): import { TranscriptPanel } from "../../src/components/TranscriptPanel";

describe("TranscriptPanel", () => {
  it.todo("typing calls onChange");
  it.todo("Plan is disabled when empty or over maxChars");
  it.todo("Ctrl+Enter triggers onPlan");
  it.todo("shows transcriber warnings");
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
// import userEvent from "@testing-library/user-event";
// import { describe, expect, it, vi } from "vitest";
// import { TranscriptPanel } from "../../src/components/TranscriptPanel";
//
// const props = { onChange: vi.fn(), onPlan: vi.fn(), busy: false, maxChars: 10 };
//
// describe("TranscriptPanel", () => {
//   it("editing calls onChange", async () => {
//     const onChange = vi.fn();
//     render(<TranscriptPanel {...props} value="" onChange={onChange} />);
//     await userEvent.type(screen.getByLabelText("Transcript"), "a");
//     expect(onChange).toHaveBeenCalledWith("a");
//   });
//
//   it("Plan is disabled when empty or over the limit", () => {
//     const { rerender } = render(<TranscriptPanel {...props} value="  " />);
//     expect(screen.getByRole("button", { name: /plan/i })).toBeDisabled();
//     rerender(<TranscriptPanel {...props} value="this is far too long" />);
//     expect(screen.getByRole("button", { name: /plan/i })).toBeDisabled();
//   });
//
//   it("Ctrl+Enter triggers onPlan", () => {
//     const onPlan = vi.fn();
//     render(<TranscriptPanel {...props} value="hi" onPlan={onPlan} />);
//     fireEvent.keyDown(screen.getByLabelText("Transcript"), { key: "Enter", ctrlKey: true });
//     expect(onPlan).toHaveBeenCalled();
//   });
// });
