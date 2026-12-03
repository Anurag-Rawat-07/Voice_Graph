/*
 * =====================================================================================
 * frontend/tests/unit/ApprovalDialog.test.tsx
 * PURPOSE: unit tests for ApprovalDialog (src/components/ApprovalDialog).
 * MILESTONE: M6.
 * LEARN FIRST: Vitest (describe/it/vi.mock), Testing Library queries by role/label, userEvent
 *   (ROADMAP M6, M9).
 * CONTENTS TO IMPLEMENT: turn each it.todo into a real test. Setup: jsdom HTMLDialogElement.showModal polyfill.
 * EDGE CASES & SAFETY: never hit the network — mock src/lib/api.ts / src/lib/ws.ts.
 * REFERENCES: Vitest docs "Mocking"; Testing Library docs "Queries", "user-event".
 * =====================================================================================
 */
import { describe, it } from "vitest";
// TODO(M6): import { ApprovalDialog } from "../../src/components/ApprovalDialog";

describe("ApprovalDialog", () => {
  it.todo("Reject has initial focus (safe default)");
  it.todo("Approve calls onDecided(true)");
  it.todo("destructive steps show a warning and a specific confirm label");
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
// import userEvent from "@testing-library/user-event";
// import { describe, expect, it, vi } from "vitest";
// import { ApprovalDialog } from "../../src/components/ApprovalDialog";
// import * as api from "../../src/lib/api";
// import { makeStep } from "./fixtures";
//
// vi.mock("../../src/lib/api", async (importOriginal) => ({
//   ...(await importOriginal<typeof api>()), approveStep: vi.fn(async () => undefined),
// }));
//
// const destructive = makeStep("d", [], { risk: "destructive", tool: "delete_note" });
//
// // jsdom renders a closed <dialog> as hidden, so queries use { hidden: true }.
// describe("ApprovalDialog", () => {
//   it("focuses Reject initially (safe default)", () => {
//     render(<ApprovalDialog runId="r" step={destructive} argumentsPreview="{}" onDecided={vi.fn()} />);
//     expect(screen.getByRole("button", { name: "Reject", hidden: true })).toHaveFocus();
//   });
//
//   it("shows the destructive warning and an explicit confirm label", () => {
//     render(<ApprovalDialog runId="r" step={destructive} argumentsPreview="{}" onDecided={vi.fn()} />);
//     expect(screen.getByText(/permanently changes or deletes/)).toBeInTheDocument();
//     expect(screen.getByRole("button", { name: "Run destructive step", hidden: true })).toBeInTheDocument();
//   });
//
//   it("approve calls the API with approved=true", async () => {
//     const onDecided = vi.fn();
//     render(<ApprovalDialog runId="r" step={destructive} argumentsPreview="{}" onDecided={onDecided} />);
//     await userEvent.click(screen.getByRole("button", { name: "Run destructive step", hidden: true }));
//     expect(api.approveStep).toHaveBeenCalledWith("r", "d", true);
//     expect(onDecided).toHaveBeenCalledWith(true);
//   });
// });
