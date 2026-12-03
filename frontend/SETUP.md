# frontend/SETUP.md — generate the Vite project (milestone M1)

PURPOSE: the exact commands M1 runs to create the frontend tooling. The config files
(`package.json`, `tsconfig*.json`, `vite.config.ts`) are generated, not hand-written (scaffold
rule 4). The `src/` stubs already exist, so we generate into a temporary folder and merge.

MILESTONE: M1 (generate + Tailwind + React Flow + Vitest), M9 (Playwright).

LEARN FIRST: npm and `package.json` scripts, Vite, TypeScript `strict`, Tailwind's Vite plugin,
Vitest with jsdom (see ROADMAP M1).

> Adding dependencies normally needs an ADR (CLAUDE.md). The packages below are pre-approved by
> the project brief. Record them in `docs/DECISIONS.md` as ADR-003 "Frontend stack" when you run
> these commands.

## 1. Generate the Vite React + TypeScript template

```bash
cd frontend
npm create vite@latest .vite-tmp -- --template react-ts
# Move the generated tooling files in, but do NOT overwrite our existing src/ stubs:
cp .vite-tmp/package.json .vite-tmp/index.html .vite-tmp/vite.config.ts \
   .vite-tmp/tsconfig*.json .vite-tmp/eslint.config.js .
cp -n .vite-tmp/.gitignore . 2>/dev/null || true
mkdir -p public && cp -rn .vite-tmp/public/. public/ 2>/dev/null || true
# Remove the temp folder yourself after checking it (agents: ask first).
npm install
```

Check `index.html` loads `/src/main.tsx` (our stub). Delete the template's `src/App.css` and
`src/assets` if they were copied (they should not be).

## 2. Tailwind CSS (Vite plugin)

```bash
npm install -D tailwindcss @tailwindcss/vite
```

Then add `tailwindcss()` to `plugins` in `vite.config.ts`. `src/styles/index.css` already starts
with `@import "tailwindcss";` (see that file). Check the current Tailwind docs, "Installing with
Vite", for the exact steps for your version.

## 3. Graph libraries

```bash
npm install @xyflow/react dagre
npm install -D @types/dagre
```

## 4. Unit testing: Vitest + Testing Library

```bash
npm install -D vitest jsdom @testing-library/react @testing-library/user-event @testing-library/jest-dom
```

- In `vite.config.ts`, add `test: { environment: "jsdom", globals: false, setupFiles:
  ["./tests/setup.ts"], include: ["tests/unit/**/*.test.{ts,tsx}"] }`. Use
  `/// <reference types="vitest/config" />` at the top.
- Create `tests/setup.ts` with `import "@testing-library/jest-dom/vitest";`.
- Add the scripts `"test": "vitest"` and `"test:run": "vitest run"` to `package.json`.

## 5. End-to-end testing: Playwright (M9, can be done in M1)

```bash
npm install -D @playwright/test
npx playwright install --with-deps chromium
```

- Create `playwright.config.ts` with `testDir: "tests/e2e"`, a `webServer` running
  `npm run dev`, and Chromium launch args for a fake microphone:
  `--use-fake-ui-for-media-stream` and `--use-fake-device-for-media-stream`.
- Add the script `"test:e2e": "playwright test"`.

## 6. TypeScript strictness

In `tsconfig.app.json` keep `"strict": true` and add `"noUncheckedIndexedAccess": true`. Add
`"@typescript-eslint/no-explicit-any": "error"` to `eslint.config.js`.

## 7. Verify

```bash
npm run lint && npm run test -- --run && npm run build
```

Then update the README Commands table and tick the M1 frontend task in `docs/ROADMAP.md`.

## Environment

- `VITE_API_BASE_URL`: the backend URL as seen from the browser, e.g. the local backend on port
  8000. This is the only frontend env var, and it is public (never a secret).

## 8. Reference config files (answer key)

These are the config files the steps above ask you to create. The Vitest `test` block and
`tests/setup.ts` were verified on 2026-12-03 in a scratch project (tsc strict clean, Vitest 38
passed); the `plugins`/`proxy` lines and the Playwright config are (untested). Versions move fast: compare with the current docs before copying.

`vite.config.ts` (merge the `test` block into the file Vite generated; keep its `react()` and
`tailwindcss()` plugins, and add a dev proxy so `/api` and `/ws` reach the backend):

```ts
/// <reference types="vitest/config" />
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      "/api": "http://localhost:8000",
      "/ws": { target: "ws://localhost:8000", ws: true },
    },
  },
  test: {
    environment: "jsdom",
    globals: false,
    setupFiles: ["./tests/setup.ts"],
    include: ["tests/unit/**/*.test.{ts,tsx}"],
  },
});
```

`tests/setup.ts` (the `afterEach(cleanup)` line is REQUIRED when `globals: false`, otherwise
components from earlier tests stay mounted and queries find duplicates):

```ts
import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach } from "vitest";

// With `globals: false`, Testing Library cannot register its automatic cleanup, so we
// unmount everything rendered by the previous test ourselves.
afterEach(cleanup);

// jsdom does not implement <dialog>.showModal()/close(): minimal stand-ins so dialogs open.
HTMLDialogElement.prototype.showModal ??= function showModal(this: HTMLDialogElement) {
  this.open = true;
};
HTMLDialogElement.prototype.close ??= function close(this: HTMLDialogElement) {
  this.open = false;
};
```

`playwright.config.ts`:

```ts
import { defineConfig, devices } from "@playwright/test";

// Playwright starts the Vite dev server itself (webServer) and gives Chromium a FAKE
// microphone, so the push-to-talk flow works in CI without hardware or permission popups.
export default defineConfig({
  testDir: "tests/e2e",
  timeout: 30_000,
  use: {
    baseURL: "http://localhost:5173",
    trace: "on-first-retry",
    launchOptions: { args: ["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"] },
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  webServer: { command: "npm run dev -- --port 5173", url: "http://localhost:5173", reuseExistingServer: true },
});
```
