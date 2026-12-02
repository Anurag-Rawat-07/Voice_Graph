/*
 * =====================================================================================
 * frontend/tests/unit/useWorkflow.test.tsx
 * PURPOSE: unit tests for useWorkflow (src/hooks/useWorkflow).
 * MILESTONE: M3.
 * LEARN FIRST: Vitest (describe/it/vi.mock), Testing Library queries by role/label, userEvent
 *   (ROADMAP M3, M9).
 * CONTENTS TO IMPLEMENT: turn each it.todo into a real test. Setup: vi.mock('../../src/lib/api'); renderHook + act.
 * EDGE CASES & SAFETY: never hit the network — mock src/lib/api.ts / src/lib/ws.ts.
 * REFERENCES: Vitest docs "Mocking"; Testing Library docs "Queries", "user-event".
 * =====================================================================================
 */
import { describe, it } from "vitest";
// TODO(M3): import { useWorkflow } from "../../src/hooks/useWorkflow";

describe("useWorkflow", () => {
  it.todo("plan() stores the returned workflow and clears busy");
  it.todo("plan() error exposes the API detail message");
  it.todo("ignores a stale plan response superseded by a newer one");
  it.todo("run() saves dirty edits before startRun");
});
