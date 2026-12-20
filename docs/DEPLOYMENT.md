# Deployment and free-tier limits

Phase 1 hosting target: ₹0 mandatory monthly cost. No hosted project is created in Phase 0. Account selection happens later, after the owner names each account.

Limits below were checked against provider documentation in December 2026. Recheck them before Phase 11.

## 1. Target topology

| Component | Service | Plan |
|---|---|---|
| Frontend | Cloudflare Pages | Free |
| Backend | Render web service | Free |
| Database | Supabase PostgreSQL | Free |
| Auth | Supabase Auth | Free |
| Source | GitHub | Free |

If a free tier disappears or becomes paid-only, stop and propose alternatives. Do not silently upgrade.

## 2. Current free-tier constraints

### Supabase Free

- 500 MB database size per project
- 5 GB egress
- 50,000 monthly active users
- 2 active free projects
- Shared CPU, 500 MB RAM
- No automatic backups or point-in-time recovery
- Free projects pause after about 1 week of low database activity
- Paused projects can be restored for up to 1 year

Keep the A1 catalog small. Avoid chatty polling. Export data manually.

### Supabase Auth email

Built-in email is not a production mailer:

- about 2 messages per hour
- delivery limited to organization team-member addresses
- not covered by an SLA

Email verification and password reset for real users will use custom SMTP on a free provider. Ask the owner which provider and account to use before configuring it. A paid email plan must not be chosen without approval. Built-in Supabase mail is not used for real users.

### Render Free web service

- Spins down after 15 minutes without inbound traffic
- Next request can take about one minute to wake
- 750 free instance hours per workspace per month
- Local filesystem is ephemeral
- Render describes free instances as unsuitable for production; this project accepts that risk only for a small beta

The SPA must handle cold start with a clear loading state and retry. Do not keep the service awake with constant polling; that would burn the monthly hour budget.

Do not use Render free Postgres. It expires after 30 days. The database stays on Supabase.

### Cloudflare Pages Free

- Static asset requests are free and unlimited
- 500 builds per month
- 1 concurrent build
- 20,000 files per site
- 25 MiB maximum file size
- SPA fallback works if the deploy has no top-level `404.html`
- A `_redirects` rule `/* /index.html 200` is the explicit fallback

Do not add Pages Functions unless a later approved need appears. Functions consume the Workers free quota.

### GitHub Free

Used only after the owner chooses the GitHub account and repository. This workspace currently sits under a home-directory Git repo and must not reuse that remote.

## 3. Environment variables

Frontend, public only:

```text
VITE_SUPABASE_URL=
VITE_SUPABASE_ANON_KEY=
VITE_API_BASE_URL=
```

Backend:

```text
DATABASE_URL=
SUPABASE_URL=
SUPABASE_JWKS_URL=
CORS_ORIGINS=
LOG_LEVEL=INFO
```

Add `SUPABASE_JWT_SECRET` only if the chosen project still requires HS256 verification. Add a service-role key only if an approved server-side admin task needs it.

## 4. Production CORS

Set `CORS_ORIGINS` to the exact Cloudflare Pages production origin. Preview URLs stay blocked unless the owner later approves them.

## 5. Cold start behavior

1. User opens the SPA from Cloudflare Pages. This does not depend on Render.
2. The first API call may wait while Render wakes.
3. The UI shows that the learning service is starting, then retries with backoff.
4. `/health` is the wake-up probe.

## 6. Manual backup

Supabase Free has no automatic backups. Before beta and then on a regular cadence:

1. Export with `pg_dump` using the owner-approved database credentials.
2. Store the dump off the Render filesystem, in a location the owner chooses.
3. Keep at least one offline copy of catalog seed files in Git, without user data.
4. Practice a restore into a non-production database before relying on the dump.

Exact commands will be written in Phase 11 after the database account exists.

## 7. Pause and inactivity

If the Supabase project pauses, the API will fail until the owner resumes it. Beta operations should include a simple activity check. Do not add a paid keep-alive service.

## 8. Deployment checklist preview

- Owner-approved GitHub, Supabase, Render, and Cloudflare accounts
- Production env vars set in each host, not in Git
- Alembic migrations applied to the production database
- Catalog seed applied from reviewed files
- CORS locked to the real frontend origin
- Health, auth, dashboard, lesson, flashcard, quiz, and progress smoke tests
- Cold-start path verified
- Backup export tested
