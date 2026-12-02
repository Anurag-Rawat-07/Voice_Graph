/*
 * =====================================================================================
 * frontend/src/components/ErrorDebugPanel.tsx
 * PURPOSE: for a failed step: show the raw error, ask the AI debugger for an explanation
 *   (POST .../explain), show the suggested argument changes as a diff, let the user edit the
 *   arguments and retry ONLY that step. The suggestion is never applied without a click.
 * MILESTONE: M7.
 * LEARN FIRST: async UI states, showing diffs of JSON objects, "human in the loop" UX
 *   (ROADMAP M7).
 *
 * CONTENTS TO IMPLEMENT:
 *   props: { runId: string; step: Step; stepRun: StepRun; onRetried(): void }
 *   - raw error in a <pre>
 *   - "Explain with AI" button -> api.explainStep (via a small hook) -> show summary,
 *     likely_cause, category badge, confidence
 *   - suggested_arguments: side-by-side current vs suggested (changed keys highlighted);
 *     "Use suggestion" copies it into the editor (does NOT retry)
 *   - JSON argument editor (validate on change) + "Retry step" button -> api.retryStep
 *   - for write/destructive steps note that retry will ask for approval again
 *
 * EDGE CASES & SAFETY: AI text rendered as plain text; explain failures shown gracefully;
 *   disable buttons while requests are in flight; never auto-retry.
 * TESTS: tests/unit/ErrorDebugPanel.test.tsx — explanation rendered from mocked api; "Use
 *   suggestion" fills the editor but does not call retryStep; Retry calls retryStep with edited
 *   args.
 * REFERENCES: React docs "Managing State"; OWASP "LLM09 Overreliance".
 * =====================================================================================
 */
import type { ReactElement } from "react";
import type { Step, StepRun } from "../lib/types";

export interface ErrorDebugPanelProps {
  runId: string;
  step: Step;
  stepRun: StepRun;
  onRetried: () => void;
}

export function ErrorDebugPanel(_props: ErrorDebugPanelProps): ReactElement {
  // TODO(M7): explanation, suggested fix, edit + retry
  return <section aria-label="Debug failed step">Debug panel (TODO M7)</section>;
}
