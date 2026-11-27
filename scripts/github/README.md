# GitHub issue automation

`create_issues.py` turns [docs/roadmap.md](../../docs/roadmap.md) into GitHub labels, milestones,
epic issues and task issues. **The roadmap is the source of truth.** Edit it first, then re-run the script.

```bash
python3 scripts/github/create_issues.py --scope sprint1 --dry-run   # preview
python3 scripts/github/create_issues.py --scope milestone:M1         # create one milestone's issues
python3 scripts/github/create_issues.py --scope all                  # create everything still missing
```

- **Idempotent:** issues are matched by their `[ID]` title prefix (e.g. `[E3-4]`), so re-running never
  duplicates anything. It only adds what's missing and refreshes each epic's task list with issue links.
- **Scopes:** `labels`, `milestones`, `epics`, `sprint1` (roadmap §5), `milestone:M0`…`M5`, `all`.
- `--start YYYY-MM-DD` sets the Monday of week 1 for milestone due dates (default 2026-11-30).
- Issues that belong to a different milestone than their epic's first one are listed in
  `MILESTONE_OVERRIDES` inside the script.
- Needs `gh auth login` with write access to the repo.

**Status:** Phase 1 has been run. Labels, 6 milestones, 14 epics and the 19 Sprint 1 issues exist.
After the kickoff review, run `--scope all` to create the remaining 110.
