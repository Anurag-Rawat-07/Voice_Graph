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

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { useEffect, useRef, useState, type ReactElement } from "react";
// import type { RunEvent } from "../lib/types";
//
// export interface ExecutionLogProps {
//   events: RunEvent[];
//   filterStepId?: string | null;
//   onSelectStep: (stepId: string) => void;
// }
//
// // formatEvent: PURE and exhaustive. The `never` trick: if someone adds a new event type
// // to RunEvent and forgets it here, `const unreachable: never = event` stops compiling.
// export function formatEvent(event: RunEvent): string {
//   const step = event.step_id ?? "";
//   switch (event.type) {
//     case "run_started":
//       return "Run started";
//     case "run_finished":
//       return `Run finished: ${event.payload.status}`;
//     case "step_status": {
//       const p = event.payload;
//       const extra = p.error ? ` — ${p.error}` : p.duration_ms != null ? ` (${p.duration_ms} ms)` : "";
//       return `${step}: ${p.status}${p.attempt > 1 ? ` (attempt ${p.attempt})` : ""}${extra}`;
//     }
//     case "step_log":
//       return `${step}: ${event.payload.message}`;
//     case "approval_requested":
//       return `${step}: waiting for approval (${event.payload.risk})`;
//     case "approval_decided":
//       return `${step}: ${event.payload.approved ? "approved" : `not approved (${event.payload.reason})`}`;
//     default: {
//       const unreachable: never = event;
//       return String(unreachable);
//     }
//   }
// }
//
// // ExecutionLog: role="log" + aria-live="polite" lets screen readers announce new lines
// // without interrupting. Auto-scroll only when the user is already at the bottom.
// export function ExecutionLog({ events, filterStepId, onSelectStep }: ExecutionLogProps): ReactElement {
//   const listRef = useRef<HTMLOListElement>(null);
//   const [follow, setFollow] = useState(true);
//   const shown = filterStepId ? events.filter((e) => e.step_id === filterStepId) : events;
//
//   useEffect(() => {
//     const el = listRef.current;
//     if (follow && el) el.scrollTop = el.scrollHeight;
//   }, [shown.length, follow]);
//
//   const onScroll = (): void => {
//     const el = listRef.current;
//     if (el) setFollow(el.scrollHeight - el.scrollTop - el.clientHeight < 20);
//   };
//
//   return (
//     <div>
//       <ol ref={listRef} role="log" aria-live="polite" aria-label="Execution log" onScroll={onScroll} className="max-h-64 overflow-auto font-mono text-xs">
//         {shown.map((e) => (
//           <li key={e.seq}>
//             {e.step_id ? (
//               <button type="button" className="text-left hover:underline" onClick={() => onSelectStep(e.step_id ?? "")}>
//                 {formatEvent(e)}
//               </button>
//             ) : (
//               formatEvent(e)
//             )}
//           </li>
//         ))}
//       </ol>
//       {!follow && <button type="button" onClick={() => setFollow(true)}>Jump to latest</button>}
//     </div>
//   );
// }
