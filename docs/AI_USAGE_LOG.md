# AI Usage Log

Record every change where an AI tool wrote or substantially shaped code, tests or docs that
were pushed to this repo. See [CODING_STANDARDS.md § AI-Assisted Work](CODING_STANDARDS.md#ai-assisted-work).

Add one row per PR (or per commit pushed directly to `main`), newest first. Keep it factual
and short.

| Date | Author | Tool / model | Task | PR / commit | What the author reviewed or changed |
|------|--------|--------------|------|-------------|-------------------------------------|
| YYYY-MM-DD | Name | e.g. Claude Code | e.g. Draft arXiv connector and its tests | #n | e.g. Rewrote dedupe logic; added two failing-case tests |
| 2027-01-02 | Sharon Kitavi | Claude Code | Docker Compose dev stack, Dockerfiles, minimal Celery app, tests and docs | #43 | Reviewed every changed file and ran the full stack locally on the default ports, tested by making a title change |