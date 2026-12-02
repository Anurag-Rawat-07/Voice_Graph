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
