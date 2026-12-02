/*
 * =====================================================================================
 * frontend/src/hooks/useRunEvents.ts
 * PURPOSE: subscribe to a run's WebSocket events (lib/ws.ts) and reduce them into per-node view
 *   state for the graph, an ordered event list for the log, pending approvals and run status.
 * MILESTONE: M6.
 * LEARN FIRST: useReducer, pure reducers, effects with cleanup, deduplication by seq
 *   (ROADMAP M6).
 *
 * CONTENTS TO IMPLEMENT:
 *   interface RunEventsState { runStatus: RunStatus | null; nodeStates: Record<string,
 *     StepViewState>; events: RunEvent[]; pendingApprovals: string[]; lastSeq: number;
 *     socketStatus: SocketStatus }
 *   export function runEventsReducer(state, event: RunEvent): RunEventsState   (pure, exported
 *     for unit testing)
 *     - ignore event.seq <= lastSeq
 *     - step_status -> update nodeStates[step_id]
 *     - approval_requested -> add to pendingApprovals; approval_decided -> remove
 *     - run_finished -> runStatus
 *     - cap events[] length (e.g. 500) for memory
 *   export function useRunEvents(runId: string | null, stepIds: string[]): RunEventsState
 *     - initial nodeStates: every step "pending"
 *     - effect: connectRunEvents(runId, { onEvent: dispatch }) ; cleanup: socket.close()
 *     - reset state when runId changes
 *
 * EDGE CASES & SAFETY: StrictMode double-mount must not open two sockets (cleanup closes);
 *   events for unknown step ids are kept in the log but do not create nodes.
 * TESTS: tests/unit/useRunEvents.test.tsx — reducer: status transitions, dedupe, approvals;
 *   hook: closes socket on unmount (mock lib/ws).
 * REFERENCES: React docs "Extracting State Logic into a Reducer", "useReducer",
 *   "You Might Not Need an Effect".
 * =====================================================================================
 */
import type { SocketStatus } from "../lib/ws";
import type { RunEvent, RunStatus, StepViewState } from "../lib/types";

export interface RunEventsState {
  runStatus: RunStatus | null;
  nodeStates: Record<string, StepViewState>;
  events: RunEvent[];
  pendingApprovals: string[];
  lastSeq: number;
  socketStatus: SocketStatus;
}

export function runEventsReducer(state: RunEventsState, _event: RunEvent): RunEventsState {
  // TODO(M6): pure reducer (see header)
  return state;
}

export function useRunEvents(_runId: string | null, _stepIds: string[]): RunEventsState {
  // TODO(M6): useReducer + connectRunEvents with cleanup
  return {
    runStatus: null,
    nodeStates: {},
    events: [],
    pendingApprovals: [],
    lastSeq: 0,
    socketStatus: "closed",
  };
}
