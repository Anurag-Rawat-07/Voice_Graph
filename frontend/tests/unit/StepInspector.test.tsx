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
