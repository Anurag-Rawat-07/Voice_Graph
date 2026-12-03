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

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { useEffect, useState, type ReactElement } from "react";
// import type { JsonValue, Step, StepRun } from "../lib/types";
//
// export interface StepInspectorProps {
//   step: Step | null;
//   stepRun: StepRun | null;
//   editable: boolean;
//   onEditArguments: (args: Record<string, JsonValue>) => void;
// }
//
// const MAX_SHOWN = 20_000;
//
// // JsonView: tool output is UNTRUSTED. Rendering it as {text} inside <pre> means React
// // escapes it, so "<script>" shows up as text and never runs. Never use
// // dangerouslySetInnerHTML for tool output.
// export function JsonView({ value }: { value: JsonValue }): ReactElement {
//   const [expanded, setExpanded] = useState(false);
//   const text = typeof value === "string" ? value : JSON.stringify(value, null, 2);
//   const long = text.length > MAX_SHOWN;
//   return (
//     <div>
//       <pre className="max-h-80 overflow-auto rounded bg-slate-900 p-2 text-xs text-slate-100">
//         {long && !expanded ? `${text.slice(0, MAX_SHOWN)}\n…` : text}
//       </pre>
//       {long && (
//         <button type="button" onClick={() => setExpanded((e) => !e)}>
//           {expanded ? "Show less" : "Show more"}
//         </button>
//       )}
//       <button type="button" onClick={() => void navigator.clipboard?.writeText(text)}>
//         Copy
//       </button>
//     </div>
//   );
// }
//
// /** Parse the editor text; returns an error message instead of throwing. */
// export function parseArguments(text: string): { value?: Record<string, JsonValue>; error?: string } {
//   try {
//     const parsed: unknown = JSON.parse(text);
//     if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) {
//       return { error: "Arguments must be a JSON object, e.g. {\"title\": \"x\"}" };
//     }
//     return { value: parsed as Record<string, JsonValue> };
//   } catch (err) {
//     return { error: `Invalid JSON: ${(err as Error).message}` };
//   }
// }
//
// // StepInspector: details of the selected step. The arguments editor validates on blur
// // and only calls onEditArguments with VALID JSON objects.
// export function StepInspector({ step, stepRun, editable, onEditArguments }: StepInspectorProps): ReactElement {
//   const [draft, setDraft] = useState("");
//   const [error, setError] = useState<string | null>(null);
//
//   useEffect(() => {
//     setDraft(step ? JSON.stringify(step.arguments, null, 2) : "");
//     setError(null);
//   }, [step]);
//
//   if (!step) return <aside aria-label="Step inspector">Select a step</aside>;
//
//   const commit = (): void => {
//     const result = parseArguments(draft);
//     setError(result.error ?? null);
//     if (result.value) onEditArguments(result.value);
//   };
//
//   return (
//     <aside aria-label="Step inspector" className="space-y-3">
//       <h2 className="text-lg font-semibold">{step.name}</h2>
//       <p className="text-sm">
//         {step.server}/{step.tool} · risk <strong>{step.risk}</strong>
//         {step.requires_approval ? " · needs approval" : ""}
//       </p>
//       <label htmlFor="step-args" className="block text-sm font-medium">Arguments</label>
//       <textarea
//         id="step-args"
//         className="h-40 w-full rounded border p-2 font-mono text-xs"
//         value={draft}
//         readOnly={!editable}
//         onChange={(e) => setDraft(e.target.value)}
//         onBlur={editable ? commit : undefined}
//         aria-invalid={error !== null}
//         aria-describedby={error ? "step-args-error" : undefined}
//       />
//       {error && <p id="step-args-error" role="alert" className="text-sm text-red-700">{error}</p>}
//       {stepRun?.error && <><h3 className="font-medium">Error</h3><pre className="whitespace-pre-wrap text-sm text-red-700">{stepRun.error}</pre></>}
//       {stepRun?.output != null && <><h3 className="font-medium">Output</h3><JsonView value={stepRun.output} /></>}
//     </aside>
//   );
// }
