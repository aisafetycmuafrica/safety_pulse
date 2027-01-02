# client

The SafetyPulse web app: Next.js 16 (App Router), React 19, TypeScript 5, Tailwind CSS 4,
shadcn/ui (Radix) and next-intl.

## Run it

`make dev` from the repo root starts the whole stack in Docker
([infra/README.md](../infra/README.md)). To run only the web app on your machine, you need Node 22.12 or later and npm 10 or later.

```bash
cd client
npm ci            # install exactly what package-lock.json lists
npm run dev       # http://localhost:3000
```

## Check it

```bash
npm run lint          # ESLint (Next.js rules, no console, no any)
npm run typecheck     # generates route types, then tsc --noEmit
npm test              # Vitest + React Testing Library
npm run build         # production build
npm run format:check  # Prettier (format to fix)
```

CI runs lint, typecheck, test and build on every pull request that touches `client/`.

## Layout

```
client/
├── messages/en.json      # every user-facing string (next-intl)
├── src/app/              # routes; route groups (public), (app), (admin) come with the pages
├── src/components/       # feature components; ui/ holds the design system (E6-2)
├── src/i18n/request.ts   # loads messages; English only for now, no locale routing
├── src/lib/              # utilities; the generated API client arrives in E6-3
└── vitest.config.mts     # unit tests live next to their component as *.test.tsx
```

Notes:

- Text never goes straight into a component: add it to `messages/en.json` and read it with
  `useTranslations` (or `getTranslations` in async server code).
- Add shadcn/ui components with `npx shadcn@latest add <name>`; they land in `src/components/ui/`.
- `vite` is pinned to 7 through `overrides` in `package.json`. Vite 8 pulls in a dev-tools peer that
  makes npm try to install a second, incompatible Vitest. Remove the override when moving to Vitest 5,
  which also needs Node 24.15 or later.
- `AGENTS.md` is written by `next dev`; keep it committed, or every dev run shows it as a change.

Code rules: [docs/CODING_STANDARDS.md](../docs/CODING_STANDARDS.md).
Design: [docs/frontend-design/DESIGN.md](../docs/frontend-design/DESIGN.md).

Next issues that build on this: E6-2 design tokens and components (#29), E6-3 API client (#37).
