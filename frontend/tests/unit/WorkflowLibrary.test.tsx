/*
 * =====================================================================================
 * frontend/tests/unit/WorkflowLibrary.test.tsx
 * PURPOSE: unit tests for WorkflowLibrary (src/components/WorkflowLibrary).
 * MILESTONE: M8.
 * LEARN FIRST: Vitest (describe/it/vi.mock), Testing Library queries by role/label, userEvent
 *   (ROADMAP M8, M9).
 * CONTENTS TO IMPLEMENT: turn each it.todo into a real test. Setup: vi.mock('../../src/lib/api').
 * EDGE CASES & SAFETY: never hit the network — mock src/lib/api.ts / src/lib/ws.ts.
 * REFERENCES: Vitest docs "Mocking"; Testing Library docs "Queries", "user-event".
 * =====================================================================================
 */
import { describe, it } from "vitest";
// TODO(M8): import { WorkflowLibrary } from "../../src/components/WorkflowLibrary";

describe("WorkflowLibrary", () => {
  it.todo("renders saved workflows from the API");
  it.todo("shows the API error for an invalid cron");
  it.todo("Load calls onLoad with the workflow id");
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
// import { WorkflowLibrary } from "../../src/components/WorkflowLibrary";
// import * as api from "../../src/lib/api";
//
// vi.mock("../../src/lib/api", async (importOriginal) => ({
//   ...(await importOriginal<typeof api>()), listWorkflows: vi.fn(), scheduleWorkflow: vi.fn(), startRun: vi.fn(),
// }));
//
// const item = { id: "w1", title: "Morning notes", created_at: "2026-01-01T00:00:00Z", saved: true, schedule: null };
//
// describe("WorkflowLibrary", () => {
//   it("renders the list and Load calls onLoad", async () => {
//     vi.mocked(api.listWorkflows).mockResolvedValue([item]);
//     const onLoad = vi.fn();
//     render(<WorkflowLibrary onLoad={onLoad} />);
//     await userEvent.click(await screen.findByRole("button", { name: "Load" }));
//     expect(onLoad).toHaveBeenCalledWith("w1");
//   });
//
//   it("shows the API error for an invalid cron", async () => {
//     vi.mocked(api.listWorkflows).mockResolvedValue([item]);
//     vi.mocked(api.scheduleWorkflow).mockRejectedValue(new api.ApiRequestError(422, "invalid cron expression"));
//     render(<WorkflowLibrary onLoad={vi.fn()} />);
//     await userEvent.type(await screen.findByLabelText("Cron"), "nope");
//     await userEvent.click(screen.getByRole("button", { name: "Schedule" }));
//     expect(await screen.findByRole("alert")).toHaveTextContent("invalid cron expression");
//   });
// });
