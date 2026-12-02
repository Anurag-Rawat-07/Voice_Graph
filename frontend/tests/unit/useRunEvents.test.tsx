/*
 * =====================================================================================
 * frontend/tests/unit/useRunEvents.test.tsx
 * PURPOSE: unit tests for useRunEvents (src/hooks/useRunEvents).
 * MILESTONE: M6.
 * LEARN FIRST: Vitest (describe/it/vi.mock), Testing Library queries by role/label, userEvent
 *   (ROADMAP M6, M9).
 * CONTENTS TO IMPLEMENT: turn each it.todo into a real test. Setup: pure reducer tests + vi.mock('../../src/lib/ws').
 * EDGE CASES & SAFETY: never hit the network — mock src/lib/api.ts / src/lib/ws.ts.
 * REFERENCES: Vitest docs "Mocking"; Testing Library docs "Queries", "user-event".
 * =====================================================================================
 */
import { describe, it } from "vitest";
// TODO(M6): import { runEventsReducer } from "../../src/hooks/useRunEvents";

describe("useRunEvents", () => {
  it.todo("step_status updates nodeStates for that step");
  it.todo("ignores events with seq <= lastSeq (dedupe on replay)");
  it.todo("approval_requested adds and approval_decided removes a pending approval");
  it.todo("run_finished sets runStatus");
  it.todo("closes the socket on unmount");
});
