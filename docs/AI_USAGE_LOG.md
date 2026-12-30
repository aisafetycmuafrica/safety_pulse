# AI Usage Log

Record every change where an AI tool wrote or substantially shaped code, tests or docs that
were pushed to this repo. See [CODING_STANDARDS.md § AI-Assisted Work](CODING_STANDARDS.md#ai-assisted-work).

Add one row per PR (or per commit pushed directly to `main`), newest first. Keep it factual
and short.

| Date | Author | Tool / model | Task | PR / commit | What the author reviewed or changed |
|------|--------|--------------|------|-------------|-------------------------------------|
| 2026-12-26 | Paola Bashige | Claude (claude.ai) | E1-3 CI: mypy, Postgres and Redis service containers, extension setup, 80% coverage gates, Prettier check, plus service-backed server tests and three client tests | #42 | Went through the service container configuration, including environment variables and database extensions. Reviewed both CI workflows and `test_services.py`. Ran the service tests with and without `REQUIRE_SERVICES` enabled, verified that the client coverage gate fails when a test is missing, and confirmed in the CI logs that the database extension setup step completed successfully. |
| YYYY-MM-DD | Name | e.g. Claude Code | e.g. Draft arXiv connector and its tests | #n | e.g. Rewrote dedupe logic; added two failing-case tests |
