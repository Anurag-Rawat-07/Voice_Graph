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
