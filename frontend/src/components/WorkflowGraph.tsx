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
