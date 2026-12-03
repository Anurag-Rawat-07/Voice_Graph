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

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import type { KeyboardEvent, ReactElement } from "react";
//
// export interface TranscriptPanelProps {
//   value: string;
//   onChange: (value: string) => void;
//   onPlan: () => void;
//   busy: boolean;
//   maxChars: number;
//   warnings?: string[];
// }
//
// // TranscriptPanel: a CONTROLLED textarea — the parent owns `value`, we report every
// // change with onChange. That lets the voice recorder fill the same text the user edits.
// export function TranscriptPanel({ value, onChange, onPlan, busy, maxChars, warnings = [] }: TranscriptPanelProps): ReactElement {
//   const length = value.length;
//   const tooLong = length > maxChars;
//   const canPlan = value.trim().length > 0 && !tooLong && !busy;
//
//   // Ctrl+Enter (Cmd+Enter on macOS) submits, like many chat apps.
//   const onKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>): void => {
//     if (e.key === "Enter" && (e.ctrlKey || e.metaKey) && canPlan) {
//       e.preventDefault();
//       onPlan();
//     }
//   };
//
//   return (
//     <section aria-label="Transcript editor" className="space-y-2">
//       <label htmlFor="transcript" className="block font-medium">Transcript</label>
//       <textarea
//         id="transcript"
//         className="h-40 w-full rounded border p-2"
//         value={value}
//         onChange={(e) => onChange(e.target.value)}
//         onKeyDown={onKeyDown}
//         aria-describedby="transcript-count"
//         aria-invalid={tooLong}
//       />
//       <p id="transcript-count" className={`text-right text-xs ${tooLong ? "text-red-700" : "text-slate-500"}`}>
//         {length} / {maxChars}
//       </p>
//       {warnings.length > 0 && (
//         <ul className="text-sm text-amber-800">
//           {warnings.map((w) => <li key={w}>{w}</li>)}
//         </ul>
//       )}
//       <button type="button" disabled={!canPlan} onClick={onPlan} className="rounded bg-indigo-600 px-3 py-1 text-white disabled:opacity-50">
//         {busy ? "Planning…" : "Plan workflow"}
//       </button>
//     </section>
//   );
// }
