/*
 * =====================================================================================
 * frontend/src/components/WorkflowGraph.tsx
 * PURPOSE: render the workflow as a directed graph with React Flow, auto-laid out top-to-bottom
 *   with dagre, coloured live by run state; clicking a node selects it for the inspector.
 * MILESTONE: M6.
 * LEARN FIRST: React Flow (nodes, edges, custom nodeTypes, fitView), dagre layout
 *   (setGraph/setNode/setEdge/layout), useMemo for derived data (ROADMAP M6).
 *
 * CONTENTS TO IMPLEMENT:
 *   props: { workflow: Workflow; nodeStates: Record<string, StepViewState>;
 *            selectedStepId: string | null; onSelect(stepId: string): void }
 *   function layout(workflow): { nodes: Node<StepNodeData>[]; edges: Edge[] }  (pure,
 *     exported for tests) — dagre rankdir "TB", node size ~ 220x80; edge per depends_on;
 *     animated edge when the target is running
 *   - <ReactFlow nodeTypes={{ step: StepNode }} fitView nodesDraggable={false}
 *       onNodeClick=... /> + <Background/> + <Controls/>
 *   - memoise layout on workflow (positions must not jump when only states change)
 *   - keyboard: nodes focusable; Enter selects
 *
 * EDGE CASES & SAFETY: empty workflow -> empty state message; up to 15 nodes (MAX_STEPS) so no
 *   virtualisation needed; labels are text only.
 * TESTS: tests/unit/WorkflowGraph.test.tsx — layout(): diamond gives 4 nodes, 4 edges, middle
 *   nodes share a y; rendering selects a node on click (React Flow needs ResizeObserver mock).
 * REFERENCES: React Flow docs "Custom Nodes", "Layouting — Dagre"; dagre wiki "Using dagre".
 * =====================================================================================
 */
import type { ReactElement } from "react";
import type { StepViewState, Workflow } from "../lib/types";

export interface WorkflowGraphProps {
  workflow: Workflow;
  nodeStates: Record<string, StepViewState>;
  selectedStepId: string | null;
  onSelect: (stepId: string) => void;
}

export function WorkflowGraph(_props: WorkflowGraphProps): ReactElement {
  // TODO(M6): React Flow + dagre layout
  return <section aria-label="Workflow graph">Graph (TODO M6)</section>;
}

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { useMemo, type ReactElement } from "react";
// import { Background, Controls, ReactFlow, type Edge } from "@xyflow/react";
// import dagre from "dagre";
// import { StepNode, type StepFlowNode } from "./StepNode";
// import type { StepViewState, Workflow } from "../lib/types";
//
// export interface WorkflowGraphProps {
//   workflow: Workflow;
//   nodeStates: Record<string, StepViewState>;
//   selectedStepId: string | null;
//   onSelect: (stepId: string) => void;
// }
//
// const NODE_W = 220;
// const NODE_H = 90;
// const nodeTypes = { step: StepNode }; // defined OUTSIDE the component: a stable object
// const EMPTY_VIEW: StepViewState = { status: "pending", attempt: 0, durationMs: null, error: null, outputPreview: null };
//
// // layout: PURE function computing positions with dagre (a graph layout library).
// //  rankdir "TB" = top to bottom; dependencies end up above the steps that use them, and
// //  steps in the same layer end up side by side. Exported so tests can check positions.
// export function layout(workflow: Workflow): { positions: Record<string, { x: number; y: number }>; edges: Edge[] } {
//   const g = new dagre.graphlib.Graph();
//   g.setGraph({ rankdir: "TB", nodesep: 40, ranksep: 60 });
//   g.setDefaultEdgeLabel(() => ({}));
//   for (const step of workflow.steps) g.setNode(step.id, { width: NODE_W, height: NODE_H });
//   const edges: Edge[] = [];
//   for (const step of workflow.steps) {
//     for (const dep of step.depends_on) {
//       g.setEdge(dep, step.id);
//       edges.push({ id: `${dep}->${step.id}`, source: dep, target: step.id });
//     }
//   }
//   dagre.layout(g);
//   const positions: Record<string, { x: number; y: number }> = {};
//   for (const step of workflow.steps) {
//     const n = g.node(step.id);
//     positions[step.id] = { x: n.x - NODE_W / 2, y: n.y - NODE_H / 2 }; // dagre gives centres
//   }
//   return { positions, edges };
// }
//
// // WorkflowGraph: positions are memoised on the WORKFLOW only, so nodes do not jump around
// // when only their statuses change during a run.
// export function WorkflowGraph({ workflow, nodeStates, selectedStepId, onSelect }: WorkflowGraphProps): ReactElement {
//   const { positions, edges } = useMemo(() => layout(workflow), [workflow]);
//
//   const nodes: StepFlowNode[] = workflow.steps.map((step) => ({
//     id: step.id,
//     type: "step",
//     position: positions[step.id] ?? { x: 0, y: 0 },
//     data: { step, view: nodeStates[step.id] ?? EMPTY_VIEW, selected: step.id === selectedStepId },
//     focusable: true,
//     ariaLabel: `Select step ${step.name}`,
//   }));
//   const liveEdges = edges.map((e) => ({ ...e, animated: nodeStates[e.target]?.status === "running" }));
//
//   if (workflow.steps.length === 0) return <p>No steps yet. Plan a workflow first.</p>;
//   return (
//     <section aria-label="Workflow graph" className="h-full min-h-96 w-full">
//       <ReactFlow
//         nodes={nodes}
//         edges={liveEdges}
//         nodeTypes={nodeTypes}
//         fitView
//         nodesDraggable={false}
//         nodesConnectable={false}
//         onNodeClick={(_, node) => onSelect(node.id)}
//       >
//         <Background />
//         <Controls />
//       </ReactFlow>
//     </section>
//   );
// }
