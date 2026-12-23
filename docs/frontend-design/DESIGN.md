# Frontend Design

Open **[design-preview.html](design-preview.html)** in a browser for a clickable, static mock of
the key screens (light/dark, desktop/mobile). Screenshots are in [../screenshots/](../screenshots/).

## 1. Principles

1. **Signal over noise.** Every card answers *what is it, why it matters, what's the key date* at a glance.
2. **Made for low bandwidth.** Mobile-first, server-rendered, < 200 KB JS on first load, images optional (low-bandwidth mode).
3. **Honest AI.** AI-generated text carries a small ✦ "AI summary" label and a link to the source. Ask answers always show numbered sources.
4. **Never lose a deadline.** Deadlines are colour-coded and one tap from your calendar.
5. **Welcoming to newcomers.** Plain language, a glossary tooltip for jargon (RLHF, SAE, evals), and "Start here" learning paths are visible from the home page.

## 2. Information architecture

```
/                         Home: hero search, For-you/Latest feed, deadlines rail, trending, start-here paths
├── /papers               ├─ /papers/[slug]
├── /news                 ├─ /news/[slug]
├── /policy               ├─ /policy/[slug]          (region tabs: Africa · EU · US · UK · Global)
├── /events               ├─ /events/[slug]          (list | calendar toggle)
├── /opportunities        ├─ /opportunities/[slug]   ("Open to me", "Africa-friendly" quick filters)
├── /resources            ├─ /resources/[slug]
├── /orgs                 ├─ /orgs/[slug]            (list | map)
├── /topics               ├─ /topics/[slug]
├── /paths                ├─ /paths/[slug]           (learning paths)
├── /search?q=            (also ⌘K palette everywhere)
├── /ask                  (Ask SafetyPulse)
├── /c/[user]/[slug]      (public collection)
├── /signin, /verify, /onboarding
├── (app) /feed · /saved · /collections · /calendar · /submit · /notifications · /settings[/profile|/notifications|/api-keys|/data]
└── (admin) /admin · /admin/queue · /admin/reports · /admin/sources[/id] · /admin/runs · /admin/users · /admin/topics · /admin/paths · /admin/costs
```

**Global navigation:** top bar with logo, primary links (Feed, Research, Policy, Events, Opportunities, Learn), ⌘K search, Ask button, notifications bell, avatar menu.
On mobile it becomes a bottom tab bar: **Home · Explore · Ask · Saved · Me**.

## 3. Key screens

| Screen | Purpose | Main components | States |
|--------|---------|-----------------|--------|
| **Home** | Daily check-in | Search hero (signed-out), feed tabs *For you / Latest / Trending*, "Closing soon" deadlines rail, "Start here" paths, topic chips | Empty follow state → prompt to follow topics; skeleton loading |
| **List pages** (papers, news, policy, events, opportunities) | Browse & filter one type | FilterBar (chips + drawer on mobile), sort menu, ItemCard list, infinite scroll | No results → suggest removing filters; error → retry |
| **Item detail** | Decide whether to click through/apply | Title, org, key date badge, ✦ AI summary + why it matters, original description (collapsible), topics, actions (Bookmark, Remind me, Add to calendar, Share, Report), related items | Archived/expired banner |
| **Opportunities** | Find something to apply to | Quick filters: *Open to me*, *Africa-friendly*, *Remote*, *Fellowships*, *Closing in 14 days*; deadline badges | Signed-out "Open to me" → sign-in prompt |
| **Events calendar** | Plan the month | Month/agenda toggle, deadline vs event colour, subscribe (iCal) | |
| **Ask** | Get a sourced answer | Question box with examples, streaming answer with [n] citation chips, sources list, Helpful / Not helpful rating, disclaimer | Rate-limited, "not enough sources", AI unavailable |
| **Search / ⌘K** | Find anything | Command palette with grouped suggestions; full results page with facets and highlighted matches | |
| **Org / Topic pages** | Context | Header, follow button, tabs (Latest, Opportunities, Events, Paths) | |
| **Learning path** | Learn step by step | Stepper with progress, each step = resource card + "Mark done" | |
| **Onboarding** | Personalise in < 60 s | 3 steps: topics (chips) → country & career stage → digest frequency | Skip allowed |
| **Submit** | Contribute | URL field → AI pre-fill (labelled) → editable form by type → review → submit | Duplicate found → link to existing |
| **Saved / Collections** | Personal library | Tabs: Bookmarks, Collections, Reminders; drag to reorder collection | |
| **Admin: queue** | Moderate fast | Table with preview pane, keyboard shortcuts (A approve, R reject, E edit, J/K move) | |
| **Admin: sources** | Keep ingestion healthy | Health table (status dot, last success, failures, 7-day sparkline), source editor generated from connector JSON schema, "Test" dry-run preview, run log | |
| **Admin: costs** | Watch LLM spend | Daily cost bars by purpose, budget line | |

## 4. Design system

Built on **shadcn/ui** (Radix primitives + Tailwind). Tokens live in `client/src/styles/tokens.css` as CSS variables, with light and dark values.

### 4.1 Colour

| Token | Light | Dark | Use |
|-------|-------|------|-----|
| `--bg` | `#FAFAF7` | `#0E1412` | Page |
| `--surface` | `#FFFFFF` | `#151D1A` | Cards |
| `--border` | `#E4E6E1` | `#26302C` | Dividers |
| `--text` | `#14201C` | `#E8EEEB` | Body |
| `--muted` | `#5B6763` | `#9AA7A2` | Secondary text |
| `--primary` | `#0E7C66` | `#35C4A2` | Brand "pulse" green: links, primary buttons |
| `--primary-ink` | `#FFFFFF` | `#06231C` | Text on primary |
| `--accent` | `#C2410C` | `#FB923C` | Deadlines < 7 days |
| `--warn` | `#B45309` | `#FBBF24` | Deadlines < 30 days |
| `--ai` | `#6D28D9` | `#B794F6` | ✦ AI labels |

Item-type colours (dot + left border on cards): paper `#2563EB`, news `#0891B2`, policy `#7C3AED`, event `#DB2777`, opportunity `#0E7C66`, resource `#CA8A04`. All text/background pairs meet WCAG AA (4.5:1). Type is never shown by colour alone: there is always a text label too.

### 4.2 Typography
- UI: `Inter var` (self-hosted, `font-display: swap`), fallback `system-ui`.
- Scale (rem): 0.75 / 0.875 / 1 / 1.125 / 1.25 / 1.5 / 2 / 2.5. Body 1rem/1.6. Card titles 1.0625rem semibold.
- Numbers in tables/dates: `font-variant-numeric: tabular-nums`.

### 4.3 Spacing, radius, elevation
4-pt grid (`4, 8, 12, 16, 24, 32, 48`). Radius: 6 (inputs), 10 (cards), 999 (chips). Elevation: borders by default, a soft shadow only on hover/popovers.

### 4.4 Core components

| Component | Notes |
|-----------|-------|
| `ItemCard` | Variants: `compact` (lists), `rich` (feed, with summary), `row` (admin tables). Slots: type label, org logo/name, title, summary (2-line clamp), topic chips (≤3), key-date badge, badges (remote, africa_eligible, stipend), bookmark button. |
| `DeadlineBadge` | "Closes in 3 days" / "Rolling" / "Closed"; colour by urgency; full date in tooltip; `<time datetime>`. |
| `AiLabel` | ✦ + "AI summary"; tooltip explains how it was generated; link "Report a problem". |
| `FilterBar` | Chips for active filters, "Filters" button opens Sheet on mobile, Popover on desktop. Filters live in the URL (shareable). |
| `CommandSearch` | ⌘K / Ctrl-K, grouped results (Items, Orgs, Topics, Pages), recent searches. |
| `AskPanel` | Streaming markdown; citation chips `[1]` scroll to the source card; copy and share buttons. |
| `FollowButton`, `BookmarkButton` | Optimistic updates; signed-out → sign-in dialog that returns to the action. |
| `EmptyState`, `ErrorState`, `Skeleton` | Every list and page has all three. |
| `DataTable` | Admin: TanStack Table, server pagination, column filters, keyboard navigation. |

### 4.5 Motion & feedback
150–200 ms ease-out transitions. Respect `prefers-reduced-motion`. Toasts for background actions ("Saved", "Reminder set for 3 Jan").

## 5. Accessibility (WCAG 2.2 AA)
- Semantic landmarks, one `h1` per page, skip-to-content link.
- Full keyboard support. Visible focus ring (`2px var(--primary)` + offset). Radix provides the dialog/menu ARIA.
- Live region for the Ask stream and toasts. Citation chips are links with an `aria-label` ("Source 1: <title>").
- Minimum touch target 44×44 px. Text resizes to 200 % without loss.
- Playwright + axe-core checks in CI on key pages.

## 6. Performance budget
- Public pages are Server Components with ISR (`revalidate: 60`). Client JS only for interactivity.
- First-load JS ≤ 200 KB gz. LCP ≤ 2.5 s on Moto G-class over fast 3G. CLS < 0.1.
- Images: `next/image` with org logos ≤ 64 px. Low-bandwidth mode removes all images and prefetching.
- Fonts subset + preloaded; no icon fonts (lucide-react tree-shaken).

## 7. Content & tone
- Plain English, sentence case, no hype. "Closes in 3 days", not "Hurry!".
- Show sources and dates on everything. Never say "AI-verified".
- Region names: use "Africa", country names in full. Don't assume a US audience (no "fall semester", use "Northern Hemisphere autumn").
- i18n-ready: all strings in `messages/en.json` (next-intl). French is the second locale.

## 8. Frontend tech
Next.js 16 App Router · React 19 · TypeScript strict · Tailwind 4 + shadcn/ui (Radix) · TanStack Query (client data) · `openapi-typescript` + `openapi-fetch` (generated client) · react-hook-form + zod · next-intl · Playwright + axe · Vitest + Testing Library · Plausible analytics (privacy-friendly).
