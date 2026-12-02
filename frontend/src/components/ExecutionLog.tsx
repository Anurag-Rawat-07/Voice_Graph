/*
 * =====================================================================================
 * frontend/src/components/ExecutionLog.tsx
 * PURPOSE: chronological, human-readable log of run events ("12:01:03 fetch_page running
 *   (attempt 1)", "… failed: timeout after 30 s"), auto-scrolling, filterable by step.
 * MILESTONE: M6.
 * LEARN FIRST: list rendering with stable keys (event seq), auto-scroll with refs, aria-live
 *   "log" role (ROADMAP M6).
 *
 * CONTENTS TO IMPLEMENT:
 *   props: { events: RunEvent[]; filterStepId?: string | null; onSelectStep(id): void }
 *   - formatEvent(e: RunEvent): string  (pure, exported for tests; exhaustive switch on
 *     e.type with a `never` check)
 *   - <ol role="log" aria-live="polite"> ; key = e.seq
 *   - auto-scroll to bottom unless the user scrolled up ("jump to latest" button)
 *   - clicking a line selects its step
 *
 * EDGE CASES & SAFETY: messages rendered as text; long outputs not shown here (inspector does).
 * TESTS: tests/unit/ExecutionLog.test.tsx — formatEvent for each type; filter by step.
 * REFERENCES: MDN ARIA "log role"; React docs "Rendering Lists", "Manipulating the DOM with
 *   Refs"; TypeScript Handbook "Exhaustiveness checking".
 * =====================================================================================
 */
import type { ReactElement } from "react";
import type { RunEvent } from "../lib/types";

export interface ExecutionLogProps {
  events: RunEvent[];
  filterStepId?: string | null;
  onSelectStep: (stepId: string) => void;
}

export function ExecutionLog(_props: ExecutionLogProps): ReactElement {
  // TODO(M6): ordered event log
  return <ol aria-label="Execution log">{/* TODO(M6) */}</ol>;
}
