/*
 * =====================================================================================
 * frontend/tests/unit/ExecutionLog.test.tsx
 * PURPOSE: unit tests for ExecutionLog (src/components/ExecutionLog).
 * MILESTONE: M6.
 * LEARN FIRST: Vitest (describe/it/vi.mock), Testing Library queries by role/label, userEvent
 *   (ROADMAP M6, M9).
 * CONTENTS TO IMPLEMENT: turn each it.todo into a real test. Setup: fixture RunEvent list.
 * EDGE CASES & SAFETY: never hit the network — mock src/lib/api.ts / src/lib/ws.ts.
 * REFERENCES: Vitest docs "Mocking"; Testing Library docs "Queries", "user-event".
 * =====================================================================================
 */
import { describe, it } from "vitest";
// TODO(M6): import { ExecutionLog } from "../../src/components/ExecutionLog";

describe("ExecutionLog", () => {
  it.todo("formatEvent produces a readable line for every event type");
  it.todo("filters by step id");
  it.todo("clicking a line selects its step");
});

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { render, screen } from "@testing-library/react";
// import { describe, expect, it, vi } from "vitest";
// import { ExecutionLog, formatEvent } from "../../src/components/ExecutionLog";
// import { ev } from "./fixtures";
//
// describe("ExecutionLog", () => {
//   it("formats every event type", () => {
//     expect(formatEvent(ev("run_started", {}))).toBe("Run started");
//     expect(formatEvent(ev("run_finished", { status: "succeeded" }))).toBe("Run finished: succeeded");
//     expect(formatEvent(ev("step_status", { status: "failed", attempt: 2, error: "boom" }, "a"))).toBe("a: failed (attempt 2) — boom");
//     expect(formatEvent(ev("step_log", { message: "hi" }, "a"))).toBe("a: hi");
//     expect(formatEvent(ev("approval_requested", { risk: "write", tool: "t", server: "s", arguments_preview: "" }, "a"))).toContain("waiting for approval");
//     expect(formatEvent(ev("approval_decided", { approved: false, reason: "timeout" }, "a"))).toBe("a: not approved (timeout)");
//   });
//
//   it("filters by step", () => {
//     const events = [ev("step_log", { message: "from a" }, "a"), ev("step_log", { message: "from b" }, "b")];
//     render(<ExecutionLog events={events} filterStepId="b" onSelectStep={vi.fn()} />);
//     expect(screen.queryByText("a: from a")).toBeNull();
//     expect(screen.getByText("b: from b")).toBeInTheDocument();
//   });
// });
