/*
 * =====================================================================================
 * frontend/tests/unit/WorkflowLibrary.test.tsx
 * PURPOSE: unit tests for WorkflowLibrary (src/components/WorkflowLibrary).
 * MILESTONE: M8.
 * LEARN FIRST: Vitest (describe/it/vi.mock), Testing Library queries by role/label, userEvent
 *   (ROADMAP M8, M9).
 * CONTENTS TO IMPLEMENT: turn each it.todo into a real test. Setup: vi.mock('../../src/lib/api').
 * EDGE CASES & SAFETY: never hit the network — mock src/lib/api.ts / src/lib/ws.ts.
 * REFERENCES: Vitest docs "Mocking"; Testing Library docs "Queries", "user-event".
 * =====================================================================================
 */
import { describe, it } from "vitest";
// TODO(M8): import { WorkflowLibrary } from "../../src/components/WorkflowLibrary";

describe("WorkflowLibrary", () => {
  it.todo("renders saved workflows from the API");
  it.todo("shows the API error for an invalid cron");
  it.todo("Load calls onLoad with the workflow id");
});
