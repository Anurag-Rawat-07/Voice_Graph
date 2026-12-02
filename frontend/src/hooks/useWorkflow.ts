/*
 * =====================================================================================
 * frontend/src/hooks/useWorkflow.ts
 * PURPOSE: own the current workflow lifecycle on the client: plan from a transcript, keep local
 *   edits, save edits to the backend, start/cancel a run, and expose busy/error state.
 * MILESTONE: M3 (plan), M5 (run), M6 (edit/update), M8 (save/schedule/load from library).
 * LEARN FIRST: async state in React (loading/error/data), race conditions with stale requests,
 *   optimistic vs confirmed updates (ROADMAP M6).
 *
 * CONTENTS TO IMPLEMENT:
 *   function useWorkflow(): {
 *     workflow: Workflow | null; runId: string | null; busy: "idle" | "planning" | "saving" |
 *       "starting"; error: string | null;
 *     plan(transcript: string): Promise<void>        -> api.planWorkflow
 *     editStep(stepId: string, patch: Partial<Pick<Step, "name" | "arguments">>): void  (local)
 *     save(): Promise<void>                           -> api.updateWorkflow (server re-validates;
 *                                                        replace local copy with the response)
 *     run(): Promise<void>                            -> save if dirty, then api.startRun
 *     cancel(): Promise<void>; load(id: string): Promise<void>; reset(): void }
 *   - ignore responses from superseded requests (request id counter)
 *   - risk / requires_approval are display-only on the client (server recomputes)
 *
 * EDGE CASES & SAFETY: disable run while planning; show API `detail` messages (e.g. planner
 *   422) in plain text; 429 -> friendly retry message.
 * TESTS: tests/unit/useWorkflow.test.tsx — plan success/error, stale response ignored, run saves
 *   dirty edits first (mock lib/api).
 * REFERENCES: React docs "Reusing Logic with Custom Hooks", "Fetching data" caveats.
 * =====================================================================================
 */
import type { Step, Workflow } from "../lib/types";

export type WorkflowBusy = "idle" | "planning" | "saving" | "starting";

export interface UseWorkflow {
  workflow: Workflow | null;
  runId: string | null;
  busy: WorkflowBusy;
  error: string | null;
  plan: (transcript: string) => Promise<void>;
  editStep: (stepId: string, patch: Partial<Pick<Step, "name" | "arguments">>) => void;
  save: () => Promise<void>;
  run: () => Promise<void>;
  cancel: () => Promise<void>;
  reset: () => void;
}

export function useWorkflow(): UseWorkflow {
  // TODO(M3/M5/M6): implement with useState + lib/api
  return {
    workflow: null,
    runId: null,
    busy: "idle",
    error: null,
    plan: async () => undefined,
    editStep: () => undefined,
    save: async () => undefined,
    run: async () => undefined,
    cancel: async () => undefined,
    reset: () => undefined,
  };
}
