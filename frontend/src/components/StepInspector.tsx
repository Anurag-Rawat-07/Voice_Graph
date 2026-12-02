/*
 * =====================================================================================
 * frontend/src/components/StepInspector.tsx
 * PURPOSE: details of the selected step: tool, server, risk, dependencies, arguments (editable
 *   before a run), and the latest attempt's resolved input / output / error as a collapsible
 *   JSON viewer.
 * MILESTONE: M6 (view + pre-run edit), M7 (edit for retry is in ErrorDebugPanel).
 * LEARN FIRST: rendering unknown JSON safely, JSON.stringify formatting, <details>/<summary>,
 *   controlled JSON editing with validation (ROADMAP M6).
 *
 * CONTENTS TO IMPLEMENT:
 *   props: { step: Step | null; stepRun: StepRun | null; editable: boolean;
 *            onEditArguments(args: Record<string, JsonValue>): void }
 *   - empty state "Select a step"
 *   - JsonView({ value: JsonValue }) small internal component: <pre> with
 *     JSON.stringify(value, null, 2), truncated after ~20 KB with "show more"
 *   - argument editor: textarea with JSON; parse on blur; show parse errors; do not call
 *     onEditArguments with invalid JSON
 *   - copy-to-clipboard button for outputs
 *
 * EDGE CASES & SAFETY: output is untrusted — text only, never HTML; huge outputs truncated;
 *   risk is read-only (cannot be edited by the user here).
 * TESTS: tests/unit/StepInspector.test.tsx — shows output JSON; invalid JSON edit shows an
 *   error and does not call the callback.
 * REFERENCES: MDN "<details>", "JSON.stringify()", "Clipboard.writeText()".
 * =====================================================================================
 */
import type { ReactElement } from "react";
import type { JsonValue, Step, StepRun } from "../lib/types";

export interface StepInspectorProps {
  step: Step | null;
  stepRun: StepRun | null;
  editable: boolean;
  onEditArguments: (args: Record<string, JsonValue>) => void;
}

export function StepInspector(_props: StepInspectorProps): ReactElement {
  // TODO(M6): step details + JSON viewer
  return <aside aria-label="Step inspector">Inspector (TODO M6)</aside>;
}
