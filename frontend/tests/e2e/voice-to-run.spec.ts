/*
 * =====================================================================================
 * frontend/tests/e2e/voice-to-run.spec.ts
 * PURPOSE: the main user journey end to end in a real browser, with providers mocked:
 *   hold-to-talk (fake microphone) -> transcript appears -> Plan -> graph renders -> Run ->
 *   nodes turn green; a destructive step shows the approval dialog.
 * MILESTONE: M9.
 * LEARN FIRST: Playwright test runner, page.route() request mocking, Chromium fake media flags
 *   (--use-fake-ui-for-media-stream, --use-fake-device-for-media-stream), web-first assertions
 *   (ROADMAP M9).
 *
 * CONTENTS TO IMPLEMENT:
 *   test.beforeEach: page.route("**\/api/transcribe", fulfill fixed transcript JSON);
 *     page.route("**\/api/workflows/plan", fulfill a fixture Workflow with 3 steps incl. a
 *     parallel pair); page.route run endpoints; for events either a mocked backend (backend
 *     running with fake providers via env FAKE_PROVIDERS=1 — decide in M9) or a WS route
 *     (page.routeWebSocket in recent Playwright versions).
 *   test("voice to running graph"):
 *     - goto "/"; focus the talk button; keyboard.down("Space"); wait 1 s; keyboard.up("Space")
 *     - expect transcript textarea toHaveValue(fixture text)
 *     - click "Plan workflow"; expect 3 nodes (getByRole / aria-labels)
 *     - click "Run"; expect every node label to contain "Succeeded"
 *   test("destructive step asks for approval"): dialog visible, Reject -> node "Skipped".
 *
 * EDGE CASES & SAFETY: no real Groq/LLM/MCP calls in e2e (CI has no keys); keep fixtures in
 *   tests/e2e/fixtures/ when added.
 * TESTS: this IS the test; run with `npx playwright test` (make test-e2e, M9).
 * REFERENCES: Playwright docs "Writing tests", "Mock APIs", "WebSockets", "Test configuration
 *   (launchOptions)".
 * =====================================================================================
 */
import { test } from "@playwright/test";

test.fixme("voice to running graph (TODO M9)", async () => {
  // TODO(M9): see header
});

test.fixme("destructive step asks for approval (TODO M9)", async () => {
  // TODO(M9): see header
});

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Type-checked only; (untested) - check it against the current docs when you get to this milestone.
// ====================================================================================
// import { expect, test, type Page } from "@playwright/test";
//
// // Every backend call is MOCKED here: page.route() answers HTTP requests and
// // page.routeWebSocket() plays the server side of the run WebSocket. No real Groq, LLM or
// // MCP call happens, so this runs in CI without keys. The fake microphone comes from
// // Chromium flags in playwright.config.ts (--use-fake-device-for-media-stream).
//
// const step = (id: string, deps: string[], extra: Record<string, unknown> = {}) => ({
//   id, name: id, server: "notes", tool: "list_notes", arguments: {}, depends_on: deps,
//   risk: "read", requires_approval: false,
//   retry_policy: { max_attempts: 1, backoff_s: 1, retry_on: ["timeout"] }, timeout_s: 30, ...extra,
// });
// const workflow = {
//   id: "wf1", title: "Demo", transcript: "list and search my notes", created_at: "2026-01-01T00:00:00Z",
//   steps: [step("list", []), step("search_a", ["list"]), step("search_b", ["list"])],
// };
//
// /** One RunEvent JSON object with an increasing seq. */
// function eventsFor(stepIds: string[], final: string): object[] {
//   let seq = 0;
//   const e = (type: string, payload: object, step_id: string | null = null) => ({ seq: ++seq, run_id: "r1", step_id, ts: "", type, payload });
//   return [
//     e("run_started", {}),
//     ...stepIds.flatMap((id) => [e("step_status", { status: "running", attempt: 1 }, id), e("step_status", { status: final, attempt: 1, duration_ms: 12 }, id)]),
//     e("run_finished", { status: final === "succeeded" ? "succeeded" : "failed" }),
//   ];
// }
//
// async function mockBackend(page: Page): Promise<void> {
//   await page.route("**/api/health", (r) => r.fulfill({ json: { status: "ok", version: "test" } }));
//   await page.route("**/api/workflows?saved=true", (r) => r.fulfill({ json: [] }));
//   await page.route("**/api/transcribe", (r) => r.fulfill({ json: { text: workflow.transcript, language: "en", duration_s: 1, warnings: [] } }));
//   await page.route("**/api/workflows/plan", (r) => r.fulfill({ status: 201, json: workflow }));
//   await page.route("**/api/workflows/wf1/run", (r) => r.fulfill({ status: 202, json: { run_id: "r1" } }));
//   await page.route("**/api/runs/r1", (r) => r.fulfill({ json: { run: {}, step_runs: [] } }));
// }
//
// test("voice to running graph", async ({ page }) => {
//   await mockBackend(page);
//   await page.routeWebSocket(/\/ws\/runs\/r1/, (ws) => {
//     for (const event of eventsFor(["list", "search_a", "search_b"], "succeeded")) ws.send(JSON.stringify(event));
//     ws.close({ code: 1000 });
//   });
//   await page.goto("/");
//   await page.getByRole("button", { name: "Hold to talk" }).focus();
//   await page.keyboard.down("Space");
//   await page.waitForTimeout(1000);
//   await page.keyboard.up("Space");
//   await expect(page.getByLabel("Transcript", { exact: true })).toHaveValue(workflow.transcript);
//   await page.getByRole("button", { name: "Plan workflow" }).click();
//   await expect(page.getByLabel(/^Step .* status/)).toHaveCount(3);
//   await page.getByRole("button", { name: "Run", exact: true }).click();
//   await expect(page.getByLabel(/status Succeeded/)).toHaveCount(3);
// });
//
// test("destructive step asks for approval", async ({ page }) => {
//   await mockBackend(page);
//   const del = step("delete", [], { tool: "delete_note", risk: "destructive", requires_approval: true });
//   await page.route("**/api/workflows/plan", (r) => r.fulfill({ status: 201, json: { ...workflow, steps: [del] } }));
//   await page.route("**/api/runs/r1/steps/delete/approve", (r) => r.fulfill({ status: 204 }));
//   await page.routeWebSocket(/\/ws\/runs\/r1/, (ws) => {
//     ws.send(JSON.stringify({ seq: 1, run_id: "r1", step_id: null, ts: "", type: "run_started", payload: {} }));
//     ws.send(JSON.stringify({ seq: 2, run_id: "r1", step_id: "delete", ts: "", type: "approval_requested",
//       payload: { risk: "destructive", tool: "delete_note", server: "notes", arguments_preview: "{\"note_id\": 1}" } }));
//     ws.onMessage(() => undefined);
//   });
//   await page.goto("/");
//   await page.getByLabel("Transcript", { exact: true }).fill("delete note 1");
//   await page.getByRole("button", { name: "Plan workflow" }).click();
//   await page.getByRole("button", { name: "Run", exact: true }).click();
//   await expect(page.getByRole("dialog")).toBeVisible();
//   await expect(page.getByRole("button", { name: "Reject" })).toBeFocused();
//   await page.getByRole("button", { name: "Reject" }).click();
// });
