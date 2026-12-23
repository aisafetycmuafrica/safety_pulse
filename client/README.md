# client

The SafetyPulse web app: Next.js 14 (App Router), React 18, TypeScript 5, Tailwind CSS and shadcn/ui.

This folder is a placeholder until the app is scaffolded.

| What | Issue |
|------|-------|
| Next.js app scaffold, lint and test setup | E6-1 (#28) |
| Design tokens and core UI components | E6-2 (#29) |
| Generated API client and TanStack Query setup | E6-3 (#37) |

Planned layout (see [architecture.md §7](../docs/architecture.md#7-repository-layout)):

```
client/
├── src/app/(public)|(app)|(admin)/   # routes
├── src/components/                   # ui/ (design system) + feature components
├── src/lib/api/                      # generated client + query hooks
├── tests/e2e/                        # Playwright
└── package.json
```

Naming and code rules: [docs/CODING_STANDARDS.md](../docs/CODING_STANDARDS.md).
Design: [docs/frontend-design/DESIGN.md](../docs/frontend-design/DESIGN.md).
