# frontend/CLAUDE.md — TypeScript / React rules

Applies to everything under `frontend/`. The root `CLAUDE.md` rules always apply; this file only
adds to them.

## Status

The Vite project is **not generated yet**. `package.json`, `tsconfig*.json`, `vite.config.ts`,
`index.html` and the ESLint config get created in M1 by the commands in `SETUP.md`. Do not
hand-write them. JSON files cannot hold comments, so they are described here and in `SETUP.md`.

## Commands (from M1, run in `frontend/`)

```bash
npm run dev          # Vite dev server (port 5173)
npm run lint         # ESLint
npm run test         # Vitest (+ Testing Library), jsdom
npm run build        # tsc -b && vite build
npx playwright test  # e2e (M9) — added as `npm run test:e2e`
```

## Rules that matter most here

- **No `any`.** Use `unknown` and narrow it. Keep `strict: true` in tsconfig.
- **No `fetch` or `WebSocket` in components.** All network access goes through `src/lib/api.ts`
  and `src/lib/ws.ts`. Components get data from hooks.
- **Types mirror the backend.** `src/lib/types.ts` mirrors `backend/app/workflow/models.py`. When
  one changes, change the other in the same commit.
- **Components < 150 lines.** Split them when they grow, and put logic in hooks.
- **Accessibility:** every control is reachable by keyboard. Push-to-talk works with Space, and
  also with Enter on the focused button. Icon buttons have `aria-label`, status changes are
  announced through an `aria-live` region, colour is never the only signal (status nodes also
  show text or an icon), and focus is managed in dialogs.
- **Untrusted content:** transcripts, tool outputs and LLM explanations are rendered as text,
  never with `dangerouslySetInnerHTML`.
- **No secrets in the frontend.** Only `VITE_API_BASE_URL` (a public URL) may be set at build time.
- **Never auto-apply AI suggestions.** The debug panel shows the suggestion; the user edits and
  clicks retry.

## Conventions

- Folders: `lib/` (no React), `hooks/` (`useX.ts`), `components/` (`PascalCase.tsx`, one
  component per file), `styles/`.
- State: local `useState`/`useReducer` and hooks. No global store unless an ADR says so.
- Styling: Tailwind utility classes. Status colours are defined once in `StepNode.tsx` (a map from
  status to classes).
- Tests: `tests/unit/<Name>.test.tsx` uses Vitest + Testing Library. Query by role/label, not by
  CSS. Mock `lib/api.ts` with `vi.mock`, never the network itself.
- Stubs carry `// TODO(Mx)` until implemented. Keep the header comment and update it.

## Component template

```tsx
/* header: PURPOSE / MILESTONE / LEARN FIRST / CONTENTS / EDGE CASES / TESTS / REFERENCES */
export interface ThingProps { /* typed props, no any */ }

export function Thing({ ... }: ThingProps): JSX.Element {
  // hooks first, then derived values, then handlers, then JSX
}
```

## Test template

```tsx
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, it, expect, vi } from "vitest";

describe("Thing", () => {
  it("does X when Y", async () => {
    render(<Thing />);
    await userEvent.click(screen.getByRole("button", { name: /plan/i }));
    expect(screen.getByText(/.../)).toBeInTheDocument();
  });
});
```
