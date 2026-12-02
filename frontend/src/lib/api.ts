/*
 * =====================================================================================
 * frontend/src/lib/api.ts
 * PURPOSE: the ONLY place that calls the backend over HTTP. Typed functions per endpoint, one
 *   error type, timeouts via AbortController. Components never call fetch directly.
 * MILESTONE: M1 (health), M2 (transcribe), M3 (plan), M5 (run/approve), M6 (update),
 *   M7 (explain/retry), M8 (library/schedule).
 * LEARN FIRST: fetch, FormData uploads, AbortController timeouts, typed error handling,
 *   import.meta.env (ROADMAP M1/M2).
 *
 * CONTENTS TO IMPLEMENT:
 *   const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? ""   (same-origin in dev via proxy)
 *   class ApiRequestError extends Error { status; detail }
 *   async function request<T>(path, init, timeoutMs = 30_000): Promise<T>
 *     - AbortController timeout; JSON parse; non-2xx -> ApiRequestError with backend `detail`
 *   getHealth(): Promise<{ status: string }>
 *   transcribe(audio: Blob, filename = "speech.webm"): Promise<TranscriptionResult>
 *     - FormData field "file"; longer timeout (60 s)
 *   planWorkflow(transcript: string): Promise<Workflow>
 *   getWorkflow(id) / updateWorkflow(wf) / listWorkflows(saved?) / saveWorkflow(id) /
 *     scheduleWorkflow(id, cron | null)
 *   startRun(workflowId): Promise<{ run_id: string }>
 *   cancelRun(runId) / approveStep(runId, stepId, approved, note?) /
 *     retryStep(runId, stepId, args?) / explainStep(runId, stepId): Promise<DebugExplanation>
 *
 * EDGE CASES & SAFETY: never send secrets; surface 429 as a friendly "rate limited, retry in
 *   Ns" message (Retry-After); network errors -> ApiRequestError(status 0).
 * TESTS: hooks tests mock this module with vi.mock("../lib/api"); optional api.test.ts with a
 *   mocked global fetch.
 * REFERENCES: MDN "Using the Fetch API", "AbortController", "FormData"; Vite docs "Env Variables".
 * =====================================================================================
 */
import type { DebugExplanation, TranscriptionResult, Workflow } from "./types";

export class ApiRequestError extends Error {
  constructor(
    public readonly status: number,
    public readonly detail: string,
  ) {
    super(detail);
  }
}

export async function getHealth(): Promise<{ status: string }> {
  // TODO(M1)
  throw new ApiRequestError(501, "TODO(M1): getHealth");
}

export async function transcribe(_audio: Blob): Promise<TranscriptionResult> {
  // TODO(M2)
  throw new ApiRequestError(501, "TODO(M2): transcribe");
}

export async function planWorkflow(_transcript: string): Promise<Workflow> {
  // TODO(M3)
  throw new ApiRequestError(501, "TODO(M3): planWorkflow");
}

export async function updateWorkflow(_workflow: Workflow): Promise<Workflow> {
  // TODO(M6)
  throw new ApiRequestError(501, "TODO(M6): updateWorkflow");
}

export async function startRun(_workflowId: string): Promise<{ run_id: string }> {
  // TODO(M5)
  throw new ApiRequestError(501, "TODO(M5): startRun");
}

export async function approveStep(
  _runId: string,
  _stepId: string,
  _approved: boolean,
): Promise<void> {
  // TODO(M5)
  throw new ApiRequestError(501, "TODO(M5): approveStep");
}

export async function explainStep(_runId: string, _stepId: string): Promise<DebugExplanation> {
  // TODO(M7)
  throw new ApiRequestError(501, "TODO(M7): explainStep");
}

export async function retryStep(
  _runId: string,
  _stepId: string,
  _args: Record<string, unknown> | null,
): Promise<void> {
  // TODO(M7)
  throw new ApiRequestError(501, "TODO(M7): retryStep");
}
