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
