/*
 * =====================================================================================
 * frontend/tests/unit/ErrorDebugPanel.test.tsx
 * PURPOSE: unit tests for ErrorDebugPanel (src/components/ErrorDebugPanel).
 * MILESTONE: M7.
 * LEARN FIRST: Vitest (describe/it/vi.mock), Testing Library queries by role/label, userEvent
 *   (ROADMAP M7, M9).
 * CONTENTS TO IMPLEMENT: turn each it.todo into a real test. Setup: vi.mock('../../src/lib/api').
 * EDGE CASES & SAFETY: never hit the network — mock src/lib/api.ts / src/lib/ws.ts.
 * REFERENCES: Vitest docs "Mocking"; Testing Library docs "Queries", "user-event".
 * =====================================================================================
 */
import { describe, it } from "vitest";
// TODO(M7): import { ErrorDebugPanel } from "../../src/components/ErrorDebugPanel";

describe("ErrorDebugPanel", () => {
  it.todo("renders the AI explanation returned by explainStep");
  it.todo("'Use suggestion' fills the editor but does NOT call retryStep");
  it.todo("Retry calls retryStep with the edited arguments");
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
// import userEvent from "@testing-library/user-event";
// import { describe, expect, it, vi } from "vitest";
// import { ErrorDebugPanel } from "../../src/components/ErrorDebugPanel";
// import * as api from "../../src/lib/api";
// import type { StepRun } from "../../src/lib/types";
// import { makeStep } from "./fixtures";
//
// vi.mock("../../src/lib/api", () => ({ explainStep: vi.fn(), retryStep: vi.fn(async () => undefined) }));
//
// const step = makeStep("a", [], { arguments: { limit: 500 } });
// const failed: StepRun = { run_id: "r", step_id: "a", status: "failed", attempt: 1, input: {}, output: null, error: "limit too large", duration_ms: null };
//
// describe("ErrorDebugPanel", () => {
//   it("renders the explanation; Use suggestion fills the editor but does NOT retry", async () => {
//     vi.mocked(api.explainStep).mockResolvedValue({ summary: "Limit too big", likely_cause: "max is 100",
//       category: "user_input", suggested_arguments: { limit: 50 }, retry_recommended: true, confidence: 0.9 });
//     render(<ErrorDebugPanel runId="r" step={step} stepRun={failed} onRetried={vi.fn()} />);
//     await userEvent.click(screen.getByRole("button", { name: "Explain with AI" }));
//     expect(await screen.findByText("Limit too big")).toBeInTheDocument();
//     await userEvent.click(screen.getByRole("button", { name: "Use suggestion" }));
//     expect(screen.getByLabelText("Arguments for the retry")).toHaveValue(JSON.stringify({ limit: 50 }, null, 2));
//     expect(api.retryStep).not.toHaveBeenCalled();
//   });
//
//   it("Retry calls retryStep with the edited arguments", async () => {
//     const onRetried = vi.fn();
//     render(<ErrorDebugPanel runId="r" step={step} stepRun={failed} onRetried={onRetried} />);
//     const box = screen.getByLabelText("Arguments for the retry");
//     await userEvent.clear(box);
//     await userEvent.type(box, '{{"limit": 10}');
//     await userEvent.click(screen.getByRole("button", { name: "Retry step" }));
//     expect(api.retryStep).toHaveBeenCalledWith("r", "a", { limit: 10 });
//     expect(onRetried).toHaveBeenCalled();
//   });
// });
