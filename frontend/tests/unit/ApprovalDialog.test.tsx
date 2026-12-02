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
