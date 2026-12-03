/*
 * =====================================================================================
 * frontend/src/components/ApprovalDialog.tsx
 * PURPOSE: modal asking the user to approve or reject a write/destructive step before it runs,
 *   showing exactly what will happen (server, tool, resolved arguments, risk).
 * MILESTONE: M5 (API) / M6 (UI).
 * LEARN FIRST: accessible modal dialogs (<dialog>, focus trap, Escape), destructive-action UX
 *   (ROADMAP M6).
 *
 * CONTENTS TO IMPLEMENT:
 *   props: { runId: string; step: Step; argumentsPreview: string;
 *            onDecided(approved: boolean): void }
 *   - native <dialog> opened with showModal(); aria-labelledby title "Approve step?"
 *   - risk badge; destructive steps get a red warning and the confirm button text
 *     "Delete" / "Run destructive step" (never just "OK")
 *   - initial focus on "Reject" (safe default); Escape = close without deciding
 *   - Approve/Reject call api.approveStep via the parent/hook; disable while sending
 *   - if several approvals are pending, show them one at a time in order
 *
 * EDGE CASES & SAFETY: arguments shown as text; the dialog cannot pre-approve future steps;
 *   409 from the API (already decided/timed out) -> close with a message.
 * TESTS: tests/unit/ApprovalDialog.test.tsx — Reject focused initially; Approve calls the api
 *   with approved=true; destructive warning visible.
 * REFERENCES: MDN "<dialog>"; WAI-ARIA APG "Dialog (Modal) Pattern".
 * =====================================================================================
 */
import type { ReactElement } from "react";
import type { Step } from "../lib/types";

export interface ApprovalDialogProps {
  runId: string;
  step: Step;
  argumentsPreview: string;
  onDecided: (approved: boolean) => void;
}

export function ApprovalDialog(_props: ApprovalDialogProps): ReactElement {
  // TODO(M6): accessible modal with approve/reject
  return <dialog aria-label="Approve step">Approval (TODO M6)</dialog>;
}

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { useEffect, useRef, useState, type ReactElement } from "react";
// import { approveStep, ApiRequestError } from "../lib/api";
// import type { Step } from "../lib/types";
//
// export interface ApprovalDialogProps {
//   runId: string;
//   step: Step;
//   argumentsPreview: string;
//   onDecided: (approved: boolean) => void;
// }
//
// // ApprovalDialog: native <dialog> + showModal() gives a real modal for free (focus trap,
// // Escape key, backdrop). Safe defaults:
// //  - focus starts on "Reject"
// //  - Escape closes WITHOUT deciding (the step keeps waiting / times out to "skipped")
// //  - destructive steps get a red warning and an explicit confirm label, never "OK"
// export function ApprovalDialog({ runId, step, argumentsPreview, onDecided }: ApprovalDialogProps): ReactElement {
//   const dialogRef = useRef<HTMLDialogElement>(null);
//   const rejectRef = useRef<HTMLButtonElement>(null);
//   const [sending, setSending] = useState(false);
//   const [error, setError] = useState<string | null>(null);
//   const destructive = step.risk === "destructive";
//
//   useEffect(() => {
//     const dialog = dialogRef.current;
//     if (dialog && !dialog.open) dialog.showModal?.(); // showModal is missing in jsdom
//     rejectRef.current?.focus();
//   }, [step.id]);
//
//   const decide = async (approved: boolean): Promise<void> => {
//     setSending(true);
//     setError(null);
//     try {
//       await approveStep(runId, step.id, approved);
//       dialogRef.current?.close?.();
//       onDecided(approved);
//     } catch (err) {
//       // 409 = it was already decided or timed out: nothing left to approve.
//       setError(err instanceof ApiRequestError && err.status === 409 ? "This step is no longer waiting for approval." : String(err));
//     } finally {
//       setSending(false);
//     }
//   };
//
//   return (
//     <dialog ref={dialogRef} aria-labelledby="approval-title" className="max-w-lg rounded-lg p-4 shadow-xl">
//       <h2 id="approval-title" className="text-lg font-semibold">Approve step?</h2>
//       <p className="mt-1">
//         <strong>{step.name}</strong> ({step.server}/{step.tool}) — risk <strong>{step.risk}</strong>
//       </p>
//       {destructive && (
//         <p role="alert" className="mt-2 rounded bg-red-100 p-2 text-red-800">
//           Warning: this step permanently changes or deletes data.
//         </p>
//       )}
//       <pre className="mt-2 max-h-48 overflow-auto rounded bg-slate-100 p-2 text-xs">{argumentsPreview}</pre>
//       {error && <p role="alert" className="text-red-700">{error}</p>}
//       <div className="mt-4 flex justify-end gap-2">
//         <button ref={rejectRef} type="button" disabled={sending} onClick={() => void decide(false)}>
//           Reject
//         </button>
//         <button type="button" disabled={sending} onClick={() => void decide(true)}
//           className={destructive ? "bg-red-700 text-white" : "bg-indigo-600 text-white"}>
//           {destructive ? "Run destructive step" : "Approve"}
//         </button>
//       </div>
//     </dialog>
//   );
// }
