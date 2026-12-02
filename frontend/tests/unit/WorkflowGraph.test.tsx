/*
 * =====================================================================================
 * frontend/tests/unit/WorkflowGraph.test.tsx
 * PURPOSE: unit tests for WorkflowGraph (src/components/WorkflowGraph).
 * MILESTONE: M6.
 * LEARN FIRST: Vitest (describe/it/vi.mock), Testing Library queries by role/label, userEvent
 *   (ROADMAP M6, M9).
 * CONTENTS TO IMPLEMENT: turn each it.todo into a real test. Setup: ResizeObserver polyfill for React Flow in jsdom.
 * EDGE CASES & SAFETY: never hit the network — mock src/lib/api.ts / src/lib/ws.ts.
 * REFERENCES: Vitest docs "Mocking"; Testing Library docs "Queries", "user-event".
 * =====================================================================================
 */
import { describe, it } from "vitest";
// TODO(M6): import { WorkflowGraph } from "../../src/components/WorkflowGraph";

describe("WorkflowGraph", () => {
  it.todo("layout() of a diamond gives 4 nodes and 4 edges with the middle pair on one rank");
  it.todo("clicking a node calls onSelect with its step id");
  it.todo("shows an empty state for a workflow without steps");
});
