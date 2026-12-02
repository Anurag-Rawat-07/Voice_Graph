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
