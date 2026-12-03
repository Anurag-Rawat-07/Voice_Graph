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

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { useCallback, useRef, useState } from "react";
// import * as api from "../lib/api";
// import type { Step, Workflow } from "../lib/types";
//
// export type WorkflowBusy = "idle" | "planning" | "saving" | "starting";
//
// export interface UseWorkflow {
//   workflow: Workflow | null;
//   runId: string | null;
//   busy: WorkflowBusy;
//   error: string | null;
//   dirty: boolean;
//   plan: (transcript: string) => Promise<void>;
//   editStep: (stepId: string, patch: Partial<Pick<Step, "name" | "arguments">>) => void;
//   save: () => Promise<void>;
//   run: () => Promise<void>;
//   cancel: () => Promise<void>;
//   load: (id: string) => Promise<void>;
//   reset: () => void;
// }
//
// /** Error -> message for the UI (ApiRequestError already carries a friendly detail). */
// function message(err: unknown): string {
//   return err instanceof api.ApiRequestError ? err.detail : String(err);
// }
//
// // useWorkflow: all workflow state + API calls in one custom hook, so App.tsx only
// // composes components. Pattern for every action:
// //   set busy -> call api -> store result (or error) -> set busy back to "idle".
// export function useWorkflow(): UseWorkflow {
//   const [workflow, setWorkflow] = useState<Workflow | null>(null);
//   const [runId, setRunId] = useState<string | null>(null);
//   const [busy, setBusy] = useState<WorkflowBusy>("idle");
//   const [error, setError] = useState<string | null>(null);
//   const [dirty, setDirty] = useState(false);
//   // requestId: if the user plans twice quickly, only the NEWEST answer may win.
//   const requestId = useRef(0);
//
//   // track: wrap an async action with busy/error handling and stale-response protection.
//   const track = useCallback(async (kind: WorkflowBusy, action: () => Promise<Workflow | null>) => {
//     const id = ++requestId.current;
//     setBusy(kind);
//     setError(null);
//     try {
//       const result = await action();
//       if (id === requestId.current && result) setWorkflow(result);
//     } catch (err) {
//       if (id === requestId.current) setError(message(err));
//       throw err;
//     } finally {
//       if (id === requestId.current) setBusy("idle");
//     }
//   }, []);
//
//   const plan = useCallback(async (transcript: string) => {
//     setRunId(null);
//     setDirty(false);
//     await track("planning", () => api.planWorkflow(transcript.trim())).catch(() => undefined);
//   }, [track]);
//
//   const load = useCallback(async (id: string) => {
//     setRunId(null);
//     await track("planning", () => api.getWorkflow(id)).catch(() => undefined);
//   }, [track]);
//
//   // editStep: local only. risk / requires_approval are NOT editable: the server recomputes them.
//   const editStep = useCallback((stepId: string, patch: Partial<Pick<Step, "name" | "arguments">>) => {
//     setWorkflow((wf) => wf && { ...wf, steps: wf.steps.map((s) => (s.id === stepId ? { ...s, ...patch } : s)) });
//     setDirty(true);
//   }, []);
//
//   const save = useCallback(async () => {
//     if (!workflow) return;
//     await track("saving", () => api.updateWorkflow(workflow)); // server re-validates
//     setDirty(false);
//   }, [track, workflow]);
//
//   const run = useCallback(async () => {
//     if (!workflow) return;
//     try {
//       if (dirty) await save(); // never run stale edits
//       setBusy("starting");
//       const { run_id } = await api.startRun(workflow.id);
//       setRunId(run_id);
//     } catch (err) {
//       setError(message(err));
//     } finally {
//       setBusy("idle");
//     }
//   }, [dirty, save, workflow]);
//
//   const cancel = useCallback(async () => {
//     if (runId) await api.cancelRun(runId).catch((err: unknown) => setError(message(err)));
//   }, [runId]);
//
//   const reset = useCallback(() => {
//     requestId.current++;
//     setWorkflow(null);
//     setRunId(null);
//     setError(null);
//     setDirty(false);
//     setBusy("idle");
//   }, []);
//
//   return { workflow, runId, busy, error, dirty, plan, editStep, save, run, cancel, load, reset };
// }
