# Configuration and secrets

How the server gets its settings, and where staging and production secrets live
(NFR-SEC-02: secrets only in environment variables or a secret manager).

The server reads every setting through `Settings` in
[`server/app/core/config.py`](../server/app/core/config.py). Real environment variables win over
`server/.env`, and an empty variable counts as not set. The client has no settings yet.

## Local development

```bash
cd server
cp .env.example .env
```

The defaults work without a `.env` file. The Compose stack also reads `server/.env` if it exists, but
sets `ENVIRONMENT`, `DATABASE_URL` and `REDIS_URL` itself. Fill in a secret only when you work on a feature that needs it.

## Variables

| Variable | Secret | Staging / production | What it is |
|----------|--------|----------------------|------------|
| `ENVIRONMENT` | no | **required** | `local` (default), `test`, `staging` or `production` |
| `DATABASE_URL` | yes | **required** | Must start with `postgresql+asyncpg://`; change the scheme if the host gives you `postgres://` |
| `REDIS_URL` | yes | **required** | `redis://`, or `rediss://` for TLS |
| `CORS_ORIGINS` | no | **required** | JSON list of web origins, e.g. `["https://app.example.org"]` |
| `JWT_SECRET` | yes | from E4-1 | Signs access tokens; at least 32 characters |
| `GOOGLE_CLIENT_SECRET` | yes | from E4-3 | Google sign-in |
| `GITHUB_CLIENT_SECRET` | yes | from E4-3 | GitHub sign-in |
| `ANTHROPIC_API_KEY` | yes | when AI enrichment lands | Claude API |
| `TAVILY_API_KEY` | yes | when the Tavily connector lands | Tavily search |

With `ENVIRONMENT` set to `staging` or `production`, the server refuses to start while
`DATABASE_URL`, `REDIS_URL` or `CORS_ORIGINS` is missing or still has its default value. The error names
the variables, never their values. If `ENVIRONMENT` itself is missing the server assumes `local` and
skips this check, so set it first.

## Staging and production

| Where | Holds |
|-------|-------|
| Container host's environment variables | Everything in the table above, for the API, worker and beat |
| Vercel environment variables | Client settings, once there are any. Never put a secret in a `NEXT_PUBLIC_` variable: it is sent to the browser |
| GitHub repository secrets | Only what CI and deploy workflows need. The server tests need none |

- Staging and production use different values for every secret, so a staging leak does not reach production.
- Generate `JWT_SECRET` separately for each environment: `openssl rand -hex 32`.
- Paste secrets straight into the host's settings, not into chat, issues or pull requests.

The container host is chosen and set up in E1-9 (#35, staging) and E1-10 (production). Those issues
enter the values.

## Rotating a secret

Rotate straight away if a secret was committed, logged or shared.

1. Create the new value at the provider (or with `openssl` for `JWT_SECRET`).
2. Replace it in the host's environment variables and redeploy the API, worker and beat.
3. Check that `GET /api/v1/ready` returns 200, then revoke the old value.

Changing `JWT_SECRET` invalidates every access token already issued.

## Adding a setting

1. Add a field to `Settings`. Use `SecretStr` if the value is or contains a credential, and call
   `.get_secret_value()` only where it is used.
2. If staging and production cannot work without it, give it a local default and add it to
   `REQUIRED_WHEN_DEPLOYED`.
3. Add it to `server/.env.example` (a test fails if you forget) and to the table above.
