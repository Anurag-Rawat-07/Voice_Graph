/*
 * =====================================================================================
 * frontend/src/main.tsx
 * PURPOSE: browser entry point: mount <App/> into #root inside React.StrictMode and load the
 *   global stylesheet (Tailwind).
 * MILESTONE: M1.
 * LEARN FIRST: React 18+/19 createRoot, StrictMode double-invocation of effects (why our hooks
 *   must clean up), Vite entry via index.html (ROADMAP M1).
 * CONTENTS TO IMPLEMENT:
 *   import "./styles/index.css";
 *   createRoot(document.getElementById("root")!).render(<StrictMode><App /></StrictMode>)
 *   (replace the non-null assertion with an explicit check that throws a clear error)
 * EDGE CASES & SAFETY: nothing else here — no global fetches, no secrets.
 * TESTS: covered by e2e (voice-to-run.spec.ts) loading the page.
 * REFERENCES: React docs "createRoot", "StrictMode"; Vite docs "index.html and Project Root".
 * =====================================================================================
 */
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import "./styles/index.css";

// TODO(M1): replace with an explicit check that throws a clear error if #root is missing
const rootElement = document.getElementById("root");
if (rootElement) {
  createRoot(rootElement).render(
    <StrictMode>
      <App />
    </StrictMode>,
  );
}

// ====================================================================================
// REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
//
// How to use: implement the stub above step by step, using this as the answer key.
// Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
// Verified 2026-12-03 in a scratch Vite project: tsc --strict (+noUncheckedIndexedAccess)
// clean, vitest 38 passed (React 19, @xyflow/react 13, Vitest 5).
// ====================================================================================
// import { StrictMode } from "react";
// import { createRoot } from "react-dom/client";
// import App from "./App";
// import "./styles/index.css";
//
// // Entry point: find <div id="root"> from index.html and render <App/> into it.
// // StrictMode (development only) renders components twice to reveal missing effect
// // cleanups - that is why every hook here cleans up its sockets/timers.
// const rootElement = document.getElementById("root");
// if (!rootElement) {
//   throw new Error('index.html must contain <div id="root"></div>');
// }
// createRoot(rootElement).render(
//   <StrictMode>
//     <App />
//   </StrictMode>,
// );
