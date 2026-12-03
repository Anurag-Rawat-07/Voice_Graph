/*
 * =====================================================================================
 * frontend/src/App.tsx
 * PURPOSE: top-level layout and wiring. Three columns:
 *   left   = VoiceRecorder + TranscriptPanel (+ WorkflowLibrary tab)
 *   centre = WorkflowGraph (React Flow) with Plan / Run / Cancel toolbar
 *   right  = StepInspector, ExecutionLog, ErrorDebugPanel (tabs or stacked)
 *   overlay = ApprovalDialog when any step is awaiting_approval
 * MILESTONE: M1 (static layout + health badge), M2-M8 (wire each feature).
 * LEARN FIRST: component composition, lifting state up, CSS grid with Tailwind (ROADMAP M1/M6).
 *
 * CONTENTS TO IMPLEMENT:
 *   export default function App(): ReactElement
 *     state: transcript (string), selectedStepId (string | null)
 *     hooks: useWorkflow() -> { workflow, plan, update, run, runId, error, busy }
 *            useRunEvents(runId) -> { nodeStates, events, pendingApprovals }
 *     layout: <header> title + backend health badge; <main className="grid grid-cols-[20rem_1fr_24rem]">
 *     a polite aria-live region announcing status changes ("Planning…", "Step X failed")
 *   Keep it < 150 lines: App only composes; logic lives in hooks.
 *
 * EDGE CASES & SAFETY: responsive fallback to stacked columns on small screens; disable Run
 *   while planning; never render transcript/tool output as HTML.
 * TESTS: covered by component tests + e2e voice-to-run.spec.ts.
 * REFERENCES: React docs "Thinking in React", "Sharing State Between Components"; Tailwind docs
 *   "grid-template-columns".
 * =====================================================================================
 */
import type { ReactElement } from "react";

export default function App(): ReactElement {
  // TODO(M1): three-column layout + health badge; TODO(M2-M8): wire hooks and components
  return (
    <main>
      <h1>VoiceGraph</h1>
      <p>Scaffold — see docs/ROADMAP.md (M1).</p>
    </main>
  );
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
// import { ApprovalDialog } from "./components/ApprovalDialog";
// import { ErrorDebugPanel } from "./components/ErrorDebugPanel";
// import { ExecutionLog } from "./components/ExecutionLog";
// import { StepInspector } from "./components/StepInspector";
// import { TranscriptPanel } from "./components/TranscriptPanel";
// import { VoiceRecorder } from "./components/VoiceRecorder";
// import { WorkflowGraph } from "./components/WorkflowGraph";
// import { WorkflowLibrary } from "./components/WorkflowLibrary";
// import { useRunEvents } from "./hooks/useRunEvents";
// import { useWorkflow } from "./hooks/useWorkflow";
// import { getHealth, getRun } from "./lib/api";
// import type { StepRun } from "./lib/types";
//
// const MAX_TRANSCRIPT_CHARS = 2000; // mirrors the backend default; the server checks again
//
// /** "ok" / "down" badge driven by GET /api/health, re-checked every 15 s. */
// function useHealth(): "checking" | "ok" | "down" {
//   const [health, setHealth] = useState<"checking" | "ok" | "down">("checking");
//   useEffect(() => {
//     const check = (): void => void getHealth().then(() => setHealth("ok"), () => setHealth("down"));
//     check();
//     const id = setInterval(check, 15_000);
//     return () => clearInterval(id);
//   }, []);
//   return health;
// }
//
// /** Latest StepRun per step, re-fetched whenever new events arrived (lastSeq changes). */
// function useStepRuns(runId: string | null, lastSeq: number): Record<string, StepRun> {
//   const [byStep, setByStep] = useState<Record<string, StepRun>>({});
//   useEffect(() => {
//     if (!runId) return setByStep({});
//     void getRun(runId).then((detail) => {
//       const latest: Record<string, StepRun> = {};
//       for (const sr of detail.step_runs) latest[sr.step_id] = sr; // ordered oldest -> newest
//       setByStep(latest);
//     }, () => undefined);
//   }, [runId, lastSeq]);
//   return byStep;
// }
//
// // App only COMPOSES: state lives in hooks, rendering in components.
// // Layout: left = voice + transcript + library, middle = graph + log, right = inspector.
// export default function App(): ReactElement {
//   const [transcript, setTranscript] = useState("");
//   const [warnings, setWarnings] = useState<string[]>([]);
//   const [selected, setSelected] = useState<string | null>(null);
//   const [connection, setConnection] = useState(0);
//   const wf = useWorkflow();
//   const health = useHealth();
//   const stepIds = wf.workflow?.steps.map((s) => s.id) ?? [];
//   const run = useRunEvents(wf.runId, stepIds, connection);
//   const stepRuns = useStepRuns(wf.runId, run.lastSeq);
//   const selectedStep = wf.workflow?.steps.find((s) => s.id === selected) ?? null;
//   const approvalStep = wf.workflow?.steps.find((s) => s.id === run.pendingApprovals[0]) ?? null;
//   const approvalEvent = [...run.events].reverse().find((e) => e.type === "approval_requested" && e.step_id === approvalStep?.id);
//   const failedRun = selected ? stepRuns[selected] : undefined;
//   const announce = wf.busy !== "idle" ? `${wf.busy}…` : run.runStatus ? `Run ${run.runStatus}` : "";
//
//   return (
//     <div className="min-h-screen bg-slate-50 text-slate-900">
//       <header className="flex items-center justify-between border-b bg-white px-4 py-2">
//         <h1 className="text-xl font-bold">VoiceGraph</h1>
//         <span aria-label={`Backend ${health}`} className={`rounded px-2 text-sm ${health === "ok" ? "bg-green-200" : "bg-red-200"}`}>
//           backend: {health}
//         </span>
//       </header>
//       <p aria-live="polite" className="sr-only">{announce}</p>
//       <main className="grid gap-4 p-4 lg:grid-cols-[20rem_1fr_24rem]">
//         <div className="space-y-4">
//           <VoiceRecorder disabled={wf.busy !== "idle"} onTranscript={(r) => { setTranscript(r.text); setWarnings(r.warnings); }} />
//           <TranscriptPanel value={transcript} onChange={setTranscript} onPlan={() => void wf.plan(transcript)}
//             busy={wf.busy === "planning"} maxChars={MAX_TRANSCRIPT_CHARS} warnings={warnings} />
//           {wf.error && <p role="alert" className="text-red-700">{wf.error}</p>}
//           <WorkflowLibrary onLoad={(id) => void wf.load(id)} />
//         </div>
//         <div className="space-y-2">
//           {wf.workflow ? (
//             <>
//               <div className="flex gap-2">
//                 <button type="button" disabled={wf.busy !== "idle"} onClick={() => void wf.run()}>Run</button>
//                 <button type="button" disabled={!wf.runId} onClick={() => void wf.cancel()}>Cancel</button>
//                 <button type="button" disabled={!wf.dirty} onClick={() => void wf.save()}>Save edits</button>
//               </div>
//               <WorkflowGraph workflow={wf.workflow} nodeStates={run.nodeStates} selectedStepId={selected} onSelect={setSelected} />
//               <ExecutionLog events={run.events} onSelectStep={setSelected} />
//             </>
//           ) : (
//             <p>Speak or type a request, then press “Plan workflow”.</p>
//           )}
//         </div>
//         <div className="space-y-4">
//           <StepInspector step={selectedStep} stepRun={failedRun ?? null} editable={!wf.runId}
//             onEditArguments={(args) => selected && wf.editStep(selected, { arguments: args })} />
//           {wf.runId && selectedStep && failedRun?.status === "failed" && (
//             <ErrorDebugPanel runId={wf.runId} step={selectedStep} stepRun={failedRun} onRetried={() => setConnection((c) => c + 1)} />
//           )}
//         </div>
//       </main>
//       {wf.runId && approvalStep && (
//         <ApprovalDialog key={approvalStep.id} runId={wf.runId} step={approvalStep} onDecided={() => undefined}
//           argumentsPreview={approvalEvent?.type === "approval_requested" ? approvalEvent.payload.arguments_preview : ""} />
//       )}
//     </div>
//   );
// }
