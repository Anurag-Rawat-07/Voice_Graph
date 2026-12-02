/*
 * =====================================================================================
 * frontend/src/lib/types.ts
 * PURPOSE: TypeScript mirrors of the backend data model (backend/app/workflow/models.py) and
 *   API payloads, so the whole UI is typed end to end. Keep in sync with the backend.
 * MILESTONE: M3 (Workflow/Step), M5 (Run/StepRun/RunEvent), M6 (used everywhere), M7 (debug).
 * LEARN FIRST: TypeScript union types, discriminated unions, `unknown` vs `any`, readonly
 *   (ROADMAP M6).
 * CONTENTS: type declarations only (allowed in the scaffold); no runtime code. Optional later:
 *   runtime guards (isRunEvent) for data arriving over WebSocket.
 * EDGE CASES & SAFETY: tool inputs/outputs are `unknown` (untrusted JSON) — narrow before use,
 *   render as text. Datetimes arrive as ISO strings.
 * TESTS: compile-time; lib/ws tests use these types.
 * REFERENCES: TypeScript Handbook "Narrowing" (discriminated unions), "Everyday Types".
 * =====================================================================================
 */

export type RiskLevel = "read" | "write" | "destructive";

export type StepStatus =
  | "pending"
  | "running"
  | "succeeded"
  | "failed"
  | "awaiting_approval"
  | "skipped";

export type RunStatus = "pending" | "running" | "succeeded" | "failed" | "cancelled";

/** Arbitrary JSON from tools or the planner. Never trust its shape: narrow first. */
export type JsonValue =
  | string
  | number
  | boolean
  | null
  | JsonValue[]
  | { [key: string]: JsonValue };

export interface RetryPolicy {
  max_attempts: number;
  backoff_s: number;
  retry_on: Array<"timeout" | "transient">;
}

export interface Step {
  id: string;
  name: string;
  tool: string;
  server: string;
  /** May contain "{{steps.<id>.output}}" references. */
  arguments: Record<string, JsonValue>;
  depends_on: string[];
  risk: RiskLevel;
  requires_approval: boolean;
  retry_policy: RetryPolicy;
  timeout_s: number;
}

export interface Workflow {
  id: string;
  title: string;
  transcript: string;
  steps: Step[];
  created_at: string;
}

export interface WorkflowSummary {
  id: string;
  title: string;
  created_at: string;
  saved: boolean;
  schedule: string | null;
}

export interface Run {
  id: string;
  workflow_id: string;
  status: RunStatus;
  started_at: string;
  finished_at: string | null;
}

export interface StepRun {
  run_id: string;
  step_id: string;
  status: StepStatus;
  attempt: number;
  input: JsonValue;
  output: JsonValue | null;
  error: string | null;
  duration_ms: number | null;
}

export interface TranscriptionResult {
  text: string;
  language: string | null;
  duration_s: number | null;
  warnings: string[];
}

export type ErrorCategory = "user_input" | "tool_error" | "transient" | "config" | "unknown";

export interface DebugExplanation {
  summary: string;
  likely_cause: string;
  category: ErrorCategory;
  suggested_arguments: Record<string, JsonValue> | null;
  retry_recommended: boolean;
  confidence: number;
}

/** Events streamed over WS /ws/runs/{run_id}. Discriminated on `type`. */
interface EventBase {
  seq: number;
  run_id: string;
  step_id: string | null;
  ts: string;
}

export type RunEvent =
  | (EventBase & { type: "run_started"; payload: Record<string, never> })
  | (EventBase & { type: "run_finished"; payload: { status: RunStatus } })
  | (EventBase & {
      type: "step_status";
      payload: {
        status: StepStatus;
        attempt: number;
        duration_ms?: number;
        error?: string;
        output_preview?: string;
      };
    })
  | (EventBase & { type: "step_log"; payload: { message: string } })
  | (EventBase & {
      type: "approval_requested";
      payload: { risk: RiskLevel; tool: string; server: string; arguments_preview: string };
    })
  | (EventBase & { type: "approval_decided"; payload: { approved: boolean; reason: string } });

/** UI-side state of one node, folded from events by useRunEvents. */
export interface StepViewState {
  status: StepStatus;
  attempt: number;
  durationMs: number | null;
  error: string | null;
  outputPreview: string | null;
}

export interface ApiError {
  status: number;
  detail: string;
}
