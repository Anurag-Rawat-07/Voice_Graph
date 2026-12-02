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
