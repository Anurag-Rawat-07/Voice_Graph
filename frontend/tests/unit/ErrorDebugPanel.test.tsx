/*
 * =====================================================================================
 * frontend/tests/unit/ErrorDebugPanel.test.tsx
 * PURPOSE: unit tests for ErrorDebugPanel (src/components/ErrorDebugPanel).
 * MILESTONE: M7.
 * LEARN FIRST: Vitest (describe/it/vi.mock), Testing Library queries by role/label, userEvent
 *   (ROADMAP M7, M9).
 * CONTENTS TO IMPLEMENT: turn each it.todo into a real test. Setup: vi.mock('../../src/lib/api').
 * EDGE CASES & SAFETY: never hit the network — mock src/lib/api.ts / src/lib/ws.ts.
 * REFERENCES: Vitest docs "Mocking"; Testing Library docs "Queries", "user-event".
 * =====================================================================================
 */
import { describe, it } from "vitest";
// TODO(M7): import { ErrorDebugPanel } from "../../src/components/ErrorDebugPanel";

describe("ErrorDebugPanel", () => {
  it.todo("renders the AI explanation returned by explainStep");
  it.todo("'Use suggestion' fills the editor but does NOT call retryStep");
  it.todo("Retry calls retryStep with the edited arguments");
});
