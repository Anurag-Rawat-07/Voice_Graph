/*
 * =====================================================================================
 * frontend/src/components/TranscriptPanel.tsx
 * PURPOSE: show the transcript in an editable textarea so the user can correct STT mistakes
 *   BEFORE planning, then click "Plan workflow".
 * MILESTONE: M2 (display/edit), M3 (Plan button wired to useWorkflow.plan).
 * LEARN FIRST: controlled inputs, form submission, character counters (ROADMAP M2).
 *
 * CONTENTS TO IMPLEMENT:
 *   props: { value: string; onChange(v: string): void; onPlan(): void; busy: boolean;
 *            maxChars: number; warnings?: string[] }
 *   - <label htmlFor> + <textarea> (controlled), character counter "123 / 2000" turning to an
 *     error style past the limit (Plan disabled)
 *   - Ctrl/Cmd+Enter submits; Plan button disabled when empty, too long or busy
 *   - warnings from the transcriber (e.g. "no speech detected") in a note under the field
 *
 * EDGE CASES & SAFETY: transcript rendered as text only; trim whitespace before planning.
 * TESTS: tests/unit/TranscriptPanel.test.tsx — editing calls onChange; Plan disabled when empty
 *   or over limit; Ctrl+Enter triggers onPlan.
 * REFERENCES: React docs "<textarea>", "Reacting to Input with State"; MDN "<label>".
 * =====================================================================================
 */
import type { ReactElement } from "react";

export interface TranscriptPanelProps {
  value: string;
  onChange: (value: string) => void;
  onPlan: () => void;
  busy: boolean;
  maxChars: number;
  warnings?: string[];
}

export function TranscriptPanel(_props: TranscriptPanelProps): ReactElement {
  // TODO(M2): editable transcript + Plan button
  return <section aria-label="Transcript">Transcript (TODO M2)</section>;
}
