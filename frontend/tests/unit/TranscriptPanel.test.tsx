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
