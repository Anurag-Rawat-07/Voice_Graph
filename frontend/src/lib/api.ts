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

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import type {
//   DebugExplanation,
//   JsonValue,
//   Run,
//   StepRun,
//   TranscriptionResult,
//   Workflow,
//   WorkflowSummary,
// } from "./types";
//
// // BASE_URL: empty string = same origin (the Vite dev server proxies /api to the backend).
// // VITE_* variables are baked into the bundle at build time, so they must never be secrets.
// const BASE_URL: string = import.meta.env.VITE_API_BASE_URL ?? "";
//
// // ApiRequestError: one error type for every failed request. `status` 0 = network error
// // (backend down, CORS, timeout). `detail` is the backend's human-readable message.
// export class ApiRequestError extends Error {
//   constructor(
//     public readonly status: number,
//     public readonly detail: string,
//   ) {
//     super(detail);
//   }
// }
//
// // friendlyDetail: turn a non-2xx response into a message a user can act on.
// async function friendlyDetail(response: Response): Promise<string> {
//   if (response.status === 429) {
//     const wait = response.headers.get("retry-after");
//     return `Rate limited by the AI provider. Try again in ${wait ?? "a few"} seconds.`;
//   }
//   try {
//     const body: unknown = await response.json();
//     if (typeof body === "object" && body !== null && "detail" in body) {
//       const detail = (body as { detail: unknown }).detail;
//       return typeof detail === "string" ? detail : JSON.stringify(detail);
//     }
//   } catch {
//     // body was not JSON: fall through
//   }
//   return `Request failed with status ${response.status}`;
// }
//
// // request<T>: the ONLY place that calls fetch(). Components never fetch directly.
// //  - AbortController cancels the request after timeoutMs
// //  - 204 No Content returns undefined
// //  - The generic T is a promise to TypeScript about the response shape; the backend's
// //    pydantic models are the real guarantee.
// export async function request<T>(path: string, init: RequestInit = {}, timeoutMs = 30_000): Promise<T> {
//   const controller = new AbortController();
//   const timer = setTimeout(() => controller.abort(), timeoutMs);
//   let response: Response;
//   try {
//     response = await fetch(`${BASE_URL}${path}`, { ...init, signal: controller.signal });
//   } catch {
//     throw new ApiRequestError(0, "Cannot reach the backend. Is it running?");
//   } finally {
//     clearTimeout(timer);
//   }
//   if (!response.ok) throw new ApiRequestError(response.status, await friendlyDetail(response));
//   if (response.status === 204 || response.status === 202) {
//     const text = await response.text();
//     return (text ? JSON.parse(text) : undefined) as T;
//   }
//   return (await response.json()) as T;
// }
//
// /** POST/PUT a JSON body. */
// function jsonInit(method: string, body: unknown): RequestInit {
//   return { method, headers: { "content-type": "application/json" }, body: JSON.stringify(body) };
// }
//
// export const getHealth = (): Promise<{ status: string }> => request("/api/health");
//
// // transcribe: FormData builds a multipart/form-data body; do NOT set content-type
// // yourself, the browser adds the multipart boundary for you.
// export function transcribe(audio: Blob, filename = "speech.webm"): Promise<TranscriptionResult> {
//   const form = new FormData();
//   form.append("file", audio, filename);
//   return request("/api/transcribe", { method: "POST", body: form }, 60_000);
// }
//
// export const planWorkflow = (transcript: string): Promise<Workflow> =>
//   request("/api/workflows/plan", jsonInit("POST", { transcript }), 90_000);
//
// export const getWorkflow = (id: string): Promise<Workflow> => request(`/api/workflows/${id}`);
//
// export const updateWorkflow = (workflow: Workflow): Promise<Workflow> =>
//   request(`/api/workflows/${workflow.id}`, jsonInit("PUT", workflow));
//
// export const listWorkflows = (saved = true): Promise<WorkflowSummary[]> =>
//   request(`/api/workflows?saved=${saved}`);
//
// export const saveWorkflow = (id: string): Promise<WorkflowSummary> =>
//   request(`/api/workflows/${id}/save`, { method: "POST" });
//
// export const scheduleWorkflow = (id: string, cron: string | null): Promise<WorkflowSummary> =>
//   request(`/api/workflows/${id}/schedule`, jsonInit("POST", { cron }));
//
// export const startRun = (workflowId: string): Promise<{ run_id: string }> =>
//   request(`/api/workflows/${workflowId}/run`, { method: "POST" });
//
// export const getRun = (runId: string): Promise<{ run: Run; step_runs: StepRun[] }> =>
//   request(`/api/runs/${runId}`);
//
// export const cancelRun = (runId: string): Promise<void> =>
//   request(`/api/runs/${runId}/cancel`, { method: "POST" });
//
// export const approveStep = (runId: string, stepId: string, approved: boolean, note?: string): Promise<void> =>
//   request(`/api/runs/${runId}/steps/${stepId}/approve`, jsonInit("POST", { approved, note }));
//
// export const explainStep = (runId: string, stepId: string): Promise<DebugExplanation> =>
//   request(`/api/runs/${runId}/steps/${stepId}/explain`, { method: "POST" }, 90_000);
//
// export const retryStep = (runId: string, stepId: string, args: Record<string, JsonValue> | null): Promise<void> =>
//   request(`/api/runs/${runId}/steps/${stepId}/retry`, jsonInit("POST", { arguments: args }));
