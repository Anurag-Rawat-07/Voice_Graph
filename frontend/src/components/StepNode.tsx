/*
 * =====================================================================================
 * frontend/src/components/StepNode.tsx
 * PURPOSE: custom React Flow node for one step: name, server/tool, status (colour + icon + text),
 *   risk badge (read/write/destructive), attempt number and duration.
 * MILESTONE: M6.
 * LEARN FIRST: React Flow custom nodes (NodeProps, Handle), memo, accessible status
 *   (ROADMAP M6).
 *
 * CONTENTS TO IMPLEMENT:
 *   export interface StepNodeData { step: Step; view: StepViewState; selected: boolean }
 *   export const STATUS_STYLES: Record<StepStatus, { className: string; icon: string;
 *     label: string }>   — the one place status colours are defined
 *   export const RISK_STYLES: Record<RiskLevel, { className: string; label: string }>
 *   function StepNode({ data }: NodeProps<...>): ReactElement  (wrapped in memo)
 *     - <Handle type="target" position=Top/> and source at Bottom
 *     - aria-label like "Step fetch_page, status running, risk read"
 *     - running: subtle pulse; failed: red border + "Failed" text; awaiting_approval: amber
 *       with "Needs approval"; skipped: muted + strikethrough name
 *     - duration formatted "1.2 s"; attempt shown when > 1
 *
 * EDGE CASES & SAFETY: long names truncated with title attribute; colour never the only cue.
 * TESTS: tests/unit/StepNode.test.tsx — each status renders its text label; destructive badge
 *   visible; duration formatting.
 * REFERENCES: React Flow docs "Custom Nodes", "Handle"; WCAG "Use of Color".
 * =====================================================================================
 */
import type { ReactElement } from "react";
import type { Step, StepViewState } from "../lib/types";

export interface StepNodeData {
  step: Step;
  view: StepViewState;
  selected: boolean;
}

export function StepNode(_props: { data: StepNodeData }): ReactElement {
  // TODO(M6): status colours, risk badge, duration, handles
  return <div>Step (TODO M6)</div>;
}
