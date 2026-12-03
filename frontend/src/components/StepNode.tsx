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

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { memo, type ReactElement } from "react";
// import { Handle, Position, type Node, type NodeProps } from "@xyflow/react";
// import type { RiskLevel, Step, StepStatus, StepViewState } from "../lib/types";
//
// // React Flow passes our data through `node.data`; the index signature is required by
// // React Flow's Node type (data must be a Record<string, unknown>).
// export interface StepNodeData extends Record<string, unknown> {
//   step: Step;
//   view: StepViewState;
//   selected: boolean;
// }
//
// export type StepFlowNode = Node<StepNodeData, "step">;
//
// // The ONE place status colours live. Colour is never the only cue: every status also
// // has an icon and a text label (accessibility: WCAG "Use of Color").
// export const STATUS_STYLES: Record<StepStatus, { className: string; icon: string; label: string }> = {
//   pending: { className: "border-slate-300 bg-white", icon: "○", label: "Pending" },
//   running: { className: "border-blue-500 bg-blue-50 animate-pulse motion-reduce:animate-none", icon: "◔", label: "Running" },
//   succeeded: { className: "border-green-600 bg-green-50", icon: "✓", label: "Succeeded" },
//   failed: { className: "border-red-600 bg-red-50 border-2", icon: "✕", label: "Failed" },
//   awaiting_approval: { className: "border-amber-500 bg-amber-50 border-2", icon: "!", label: "Needs approval" },
//   skipped: { className: "border-slate-300 bg-slate-100 text-slate-500", icon: "–", label: "Skipped" },
// };
//
// export const RISK_STYLES: Record<RiskLevel, { className: string; label: string }> = {
//   read: { className: "bg-slate-200 text-slate-800", label: "read" },
//   write: { className: "bg-amber-200 text-amber-900", label: "write" },
//   destructive: { className: "bg-red-600 text-white", label: "destructive" },
// };
//
// /** 1234 -> "1.2 s", 80 -> "80 ms". */
// export function formatDuration(ms: number | null): string {
//   if (ms === null) return "";
//   return ms < 1000 ? `${ms} ms` : `${(ms / 1000).toFixed(1)} s`;
// }
//
// // StepNodeView: the visual part, separate from React Flow so tests can render it alone.
// export function StepNodeView({ step, view, selected }: StepNodeData): ReactElement {
//   const status = STATUS_STYLES[view.status];
//   const risk = RISK_STYLES[step.risk];
//   return (
//     <div
//       aria-label={`Step ${step.id}, status ${status.label}, risk ${risk.label}`}
//       className={`w-52 rounded-lg border px-3 py-2 text-sm shadow-sm ${status.className} ${selected ? "ring-2 ring-indigo-500" : ""}`}
//     >
//       <div className={`truncate font-semibold ${view.status === "skipped" ? "line-through" : ""}`} title={step.name}>
//         {step.name}
//       </div>
//       <div className="truncate text-xs text-slate-600">{step.server}/{step.tool}</div>
//       <div className="mt-1 flex items-center justify-between gap-2 text-xs">
//         <span>
//           <span aria-hidden="true">{status.icon} </span>
//           {status.label}
//           {view.attempt > 1 ? ` (attempt ${view.attempt})` : ""}
//         </span>
//         <span className={`rounded px-1.5 ${risk.className}`}>{risk.label}</span>
//       </div>
//       {view.durationMs !== null && <div className="text-xs text-slate-500">{formatDuration(view.durationMs)}</div>}
//     </div>
//   );
// }
//
// // StepNode: what React Flow renders. Handles are the connection points for edges
// // (target on top = incoming, source at the bottom = outgoing). memo() skips re-rendering
// // nodes whose props did not change.
// function StepNodeInner({ data }: NodeProps<StepFlowNode>): ReactElement {
//   return (
//     <>
//       <Handle type="target" position={Position.Top} />
//       <StepNodeView {...data} />
//       <Handle type="source" position={Position.Bottom} />
//     </>
//   );
// }
//
// export const StepNode = memo(StepNodeInner);
