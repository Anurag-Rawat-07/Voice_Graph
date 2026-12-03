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

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { useEffect, useReducer } from "react";
// import { connectRunEvents, type SocketStatus } from "../lib/ws";
// import type { RunEvent, RunStatus, StepViewState } from "../lib/types";
//
// export interface RunEventsState {
//   runStatus: RunStatus | null;
//   nodeStates: Record<string, StepViewState>;
//   events: RunEvent[];
//   pendingApprovals: string[];
//   lastSeq: number;
//   socketStatus: SocketStatus;
// }
//
// const MAX_EVENTS = 500;
//
// const PENDING_VIEW: StepViewState = {
//   status: "pending",
//   attempt: 0,
//   durationMs: null,
//   error: null,
//   outputPreview: null,
// };
//
// /** Fresh state for a run: every known step starts as "pending". */
// export function initialRunState(stepIds: string[]): RunEventsState {
//   const nodeStates: Record<string, StepViewState> = {};
//   for (const id of stepIds) nodeStates[id] = PENDING_VIEW;
//   return { runStatus: null, nodeStates, events: [], pendingApprovals: [], lastSeq: 0, socketStatus: "closed" };
// }
//
// // runEventsReducer: a PURE function (state, event) -> new state. No side effects, so it
// // is trivial to unit test. The `switch` on event.type is a "discriminated union": inside
// // each case TypeScript knows the exact payload shape.
// export function runEventsReducer(state: RunEventsState, event: RunEvent): RunEventsState {
//   if (event.seq <= state.lastSeq) return state; // duplicate from a replay
//   const next: RunEventsState = {
//     ...state,
//     lastSeq: event.seq,
//     events: [...state.events, event].slice(-MAX_EVENTS),
//   };
//   switch (event.type) {
//     case "run_started":
//       return { ...next, runStatus: "running" };
//     case "run_finished":
//       return { ...next, runStatus: event.payload.status };
//     case "step_status": {
//       const id = event.step_id;
//       if (!id || !(id in state.nodeStates)) return next; // unknown step: log only
//       const p = event.payload;
//       const view: StepViewState = {
//         status: p.status,
//         attempt: p.attempt,
//         durationMs: p.duration_ms ?? null,
//         error: p.error ?? null,
//         outputPreview: p.output_preview ?? null,
//       };
//       return { ...next, nodeStates: { ...state.nodeStates, [id]: view } };
//     }
//     case "approval_requested":
//       return event.step_id && !state.pendingApprovals.includes(event.step_id)
//         ? { ...next, pendingApprovals: [...state.pendingApprovals, event.step_id] }
//         : next;
//     case "approval_decided":
//       return { ...next, pendingApprovals: state.pendingApprovals.filter((s) => s !== event.step_id) };
//     case "step_log":
//       return next;
//   }
// }
//
// type Action = { kind: "event"; event: RunEvent } | { kind: "socket"; status: SocketStatus } | { kind: "reset"; stepIds: string[] };
//
// function reducer(state: RunEventsState, action: Action): RunEventsState {
//   if (action.kind === "event") return runEventsReducer(state, action.event);
//   if (action.kind === "socket") return { ...state, socketStatus: action.status };
//   return initialRunState(action.stepIds);
// }
//
// // useRunEvents: open a WebSocket for runId and fold its events into state.
// // `connection` lets the caller force a reconnect (e.g. after "Retry step", because the
// // server closes the socket when the first attempt of the run finished).
// export function useRunEvents(runId: string | null, stepIds: string[], connection = 0): RunEventsState {
//   const [state, dispatch] = useReducer(reducer, stepIds, initialRunState);
//   const stepKey = stepIds.join(",");
//
//   useEffect(() => {
//     dispatch({ kind: "reset", stepIds: stepKey ? stepKey.split(",") : [] });
//   }, [runId, stepKey]);
//
//   useEffect(() => {
//     if (!runId) return;
//     const socket = connectRunEvents(runId, {
//       onEvent: (event) => dispatch({ kind: "event", event }),
//       onStatus: (status) => dispatch({ kind: "socket", status }),
//     });
//     return () => socket.close(); // cleanup: React StrictMode mounts twice in dev
//   }, [runId, connection]);
//
//   return state;
// }
