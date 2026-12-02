/*
 * =====================================================================================
 * frontend/tests/unit/ExecutionLog.test.tsx
 * PURPOSE: unit tests for ExecutionLog (src/components/ExecutionLog).
 * MILESTONE: M6.
 * LEARN FIRST: Vitest (describe/it/vi.mock), Testing Library queries by role/label, userEvent
 *   (ROADMAP M6, M9).
 * CONTENTS TO IMPLEMENT: turn each it.todo into a real test. Setup: fixture RunEvent list.
 * EDGE CASES & SAFETY: never hit the network — mock src/lib/api.ts / src/lib/ws.ts.
 * REFERENCES: Vitest docs "Mocking"; Testing Library docs "Queries", "user-event".
 * =====================================================================================
 */
import { describe, it } from "vitest";
// TODO(M6): import { ExecutionLog } from "../../src/components/ExecutionLog";

describe("ExecutionLog", () => {
  it.todo("formatEvent produces a readable line for every event type");
  it.todo("filters by step id");
  it.todo("clicking a line selects its step");
});
