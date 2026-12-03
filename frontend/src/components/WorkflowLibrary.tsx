/*
 * =====================================================================================
 * frontend/src/components/WorkflowLibrary.tsx
 * PURPOSE: list saved workflows, load one into the graph, run it again, and set/clear a cron
 *   schedule.
 * MILESTONE: M8.
 * LEARN FIRST: list + detail UI, cron expressions, human-readable schedules (ROADMAP M8).
 *
 * CONTENTS TO IMPLEMENT:
 *   props: { onLoad(workflowId: string): void }
 *   - data via a small hook calling api.listWorkflows(saved=true) (no fetch here)
 *   - rows: title, created date, schedule (cron + plain-English hint), buttons Load / Run /
 *     Schedule
 *   - schedule editor: cron text input with presets ("every weekday 09:00"), validation error
 *     from the API shown inline; "Remove schedule"
 *   - empty state: "Save a workflow from the graph toolbar to see it here"
 *
 * EDGE CASES & SAFETY: note that scheduled runs still wait for approval on risky steps;
 *   minimum interval enforced by the backend.
 * TESTS: tests/unit/WorkflowLibrary.test.tsx — renders list from mocked api; invalid cron error
 *   shown; Load calls onLoad.
 * REFERENCES: crontab(5) man page (cron syntax); APScheduler docs "CronTrigger".
 * =====================================================================================
 */
import type { ReactElement } from "react";

export interface WorkflowLibraryProps {
  onLoad: (workflowId: string) => void;
}

export function WorkflowLibrary(_props: WorkflowLibraryProps): ReactElement {
  // TODO(M8): saved + scheduled workflows
  return <section aria-label="Workflow library">Library (TODO M8)</section>;
}

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { useCallback, useEffect, useState, type ReactElement } from "react";
// import { listWorkflows, scheduleWorkflow, startRun } from "../lib/api";
// import type { WorkflowSummary } from "../lib/types";
//
// export interface WorkflowLibraryProps {
//   onLoad: (workflowId: string) => void;
//   onRunStarted?: (runId: string) => void;
// }
//
// const PRESETS: Array<{ label: string; cron: string }> = [
//   { label: "Every weekday 09:00", cron: "0 9 * * 1-5" },
//   { label: "Every hour", cron: "0 * * * *" },
//   { label: "Every Monday 08:30", cron: "30 8 * * 1" },
// ];
//
// // useSavedWorkflows: a tiny data hook (components never call fetch themselves).
// function useSavedWorkflows(): { items: WorkflowSummary[]; error: string | null; reload: () => void } {
//   const [items, setItems] = useState<WorkflowSummary[]>([]);
//   const [error, setError] = useState<string | null>(null);
//   const reload = useCallback(() => {
//     listWorkflows(true).then(setItems, (err: unknown) => setError(String(err)));
//   }, []);
//   useEffect(reload, [reload]);
//   return { items, error, reload };
// }
//
// // ScheduleEditor: one row's cron input. The backend validates (and rejects anything more
// // frequent than every 5 minutes); its error message is shown inline.
// function ScheduleEditor({ item, onSaved }: { item: WorkflowSummary; onSaved: () => void }): ReactElement {
//   const [cron, setCron] = useState(item.schedule ?? "");
//   const [error, setError] = useState<string | null>(null);
//   const save = async (value: string | null): Promise<void> => {
//     setError(null);
//     try {
//       await scheduleWorkflow(item.id, value);
//       onSaved();
//     } catch (err) {
//       setError(err instanceof Error ? err.message : String(err));
//     }
//   };
//   return (
//     <div className="mt-1 flex flex-wrap items-center gap-2 text-sm">
//       <label htmlFor={`cron-${item.id}`}>Cron</label>
//       <input id={`cron-${item.id}`} className="w-36 rounded border px-1 font-mono" value={cron} onChange={(e) => setCron(e.target.value)} placeholder="0 9 * * 1-5" />
//       <select aria-label="Schedule presets" onChange={(e) => setCron(e.target.value)} value="">
//         <option value="" disabled>Presets…</option>
//         {PRESETS.map((p) => <option key={p.cron} value={p.cron}>{p.label}</option>)}
//       </select>
//       <button type="button" onClick={() => void save(cron.trim() || null)}>Schedule</button>
//       {item.schedule && <button type="button" onClick={() => void save(null)}>Remove schedule</button>}
//       {error && <p role="alert" className="w-full text-red-700">{error}</p>}
//     </div>
//   );
// }
//
// export function WorkflowLibrary({ onLoad, onRunStarted }: WorkflowLibraryProps): ReactElement {
//   const { items, error, reload } = useSavedWorkflows();
//   if (error) return <section aria-label="Workflow library" role="alert">{error}</section>;
//   return (
//     <section aria-label="Workflow library" className="space-y-2">
//       <h2 className="font-semibold">Saved workflows</h2>
//       <p className="text-xs text-slate-500">Scheduled runs still wait for your approval on risky steps.</p>
//       {items.length === 0 && <p>Save a workflow from the graph toolbar to see it here.</p>}
//       <ul className="space-y-3">
//         {items.map((item) => (
//           <li key={item.id} className="rounded border p-2">
//             <div className="font-medium">{item.title}</div>
//             <div className="text-xs text-slate-500">
//               {new Date(item.created_at).toLocaleString()} {item.schedule ? `· cron ${item.schedule}` : ""}
//             </div>
//             <div className="flex gap-2">
//               <button type="button" onClick={() => onLoad(item.id)}>Load</button>
//               <button type="button" onClick={() => void startRun(item.id).then((r) => onRunStarted?.(r.run_id))}>Run</button>
//             </div>
//             <ScheduleEditor item={item} onSaved={reload} />
//           </li>
//         ))}
//       </ul>
//     </section>
//   );
// }
