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

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { useState, type ReactElement } from "react";
// import { explainStep, retryStep } from "../lib/api";
// import type { DebugExplanation, JsonValue, Step, StepRun } from "../lib/types";
// import { parseArguments } from "./StepInspector";
//
// export interface ErrorDebugPanelProps {
//   runId: string;
//   step: Step;
//   stepRun: StepRun;
//   onRetried: () => void;
// }
//
// /** Keys whose value differs between current and suggested arguments. */
// export function changedKeys(current: Record<string, JsonValue>, suggested: Record<string, JsonValue>): string[] {
//   const keys = new Set([...Object.keys(current), ...Object.keys(suggested)]);
//   return [...keys].filter((k) => JSON.stringify(current[k]) !== JSON.stringify(suggested[k]));
// }
//
// // ErrorDebugPanel: the human stays in control.
// //   "Explain with AI"  -> shows the explanation (plain text, never HTML)
// //   "Use suggestion"   -> ONLY copies the suggestion into the editor
// //   "Retry step"       -> the only button that changes anything (and risky steps still
// //                         go through approval again on the server)
// export function ErrorDebugPanel({ runId, step, stepRun, onRetried }: ErrorDebugPanelProps): ReactElement {
//   const [explanation, setExplanation] = useState<DebugExplanation | null>(null);
//   const [draft, setDraft] = useState(JSON.stringify(step.arguments, null, 2));
//   const [busy, setBusy] = useState<"idle" | "explaining" | "retrying">("idle");
//   const [error, setError] = useState<string | null>(null);
//   const parsed = parseArguments(draft);
//
//   const explain = async (): Promise<void> => {
//     setBusy("explaining");
//     setError(null);
//     try {
//       setExplanation(await explainStep(runId, step.id));
//     } catch {
//       setError("The AI explanation is not available right now. The raw error is shown above.");
//     } finally {
//       setBusy("idle");
//     }
//   };
//
//   const retry = async (): Promise<void> => {
//     if (!parsed.value) return;
//     setBusy("retrying");
//     setError(null);
//     try {
//       await retryStep(runId, step.id, parsed.value);
//       onRetried();
//     } catch (err) {
//       setError(String(err));
//     } finally {
//       setBusy("idle");
//     }
//   };
//
//   const suggestion = explanation?.suggested_arguments ?? null;
//   return (
//     <section aria-label="Debug failed step" className="space-y-2 rounded border border-red-300 p-3">
//       <h2 className="font-semibold">Step “{step.name}” failed</h2>
//       <pre className="whitespace-pre-wrap text-sm text-red-800">{stepRun.error}</pre>
//       <button type="button" disabled={busy !== "idle"} onClick={() => void explain()}>
//         {busy === "explaining" ? "Asking AI…" : "Explain with AI"}
//       </button>
//       {explanation && (
//         <div className="rounded bg-slate-50 p-2 text-sm">
//           <p>{explanation.summary}</p>
//           <p className="text-slate-600">Likely cause: {explanation.likely_cause}</p>
//           <p>
//             <span className="rounded bg-slate-200 px-1">{explanation.category}</span> confidence{" "}
//             {Math.round(explanation.confidence * 100)}%
//           </p>
//           {suggestion && (
//             <>
//               <p>Suggested changes: {changedKeys(step.arguments, suggestion).join(", ") || "none"}</p>
//               <button type="button" onClick={() => setDraft(JSON.stringify(suggestion, null, 2))}>Use suggestion</button>
//             </>
//           )}
//         </div>
//       )}
//       <label htmlFor="retry-args" className="block text-sm font-medium">Arguments for the retry</label>
//       <textarea id="retry-args" className="h-32 w-full rounded border p-2 font-mono text-xs" value={draft} onChange={(e) => setDraft(e.target.value)} />
//       {parsed.error && <p role="alert" className="text-sm text-red-700">{parsed.error}</p>}
//       {step.risk !== "read" && <p className="text-sm">This step will ask for approval again.</p>}
//       <button type="button" disabled={busy !== "idle" || !parsed.value} onClick={() => void retry()}>
//         {busy === "retrying" ? "Retrying…" : "Retry step"}
//       </button>
//       {error && <p role="alert" className="text-sm text-red-700">{error}</p>}
//     </section>
//   );
// }
