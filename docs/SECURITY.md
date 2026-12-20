# Security requirements

These controls apply from the first implementation phase. Phase 0 records them; later phases must test them.

## 1. Authentication

- Supabase Auth is the only password and session authority.
- FastAPI verifies the access token on every private endpoint.
- Verification checks signature, expiry, issuer, audience, and `sub`.
- The user id comes only from the verified token.
- Expired, malformed, and wrong-audience tokens return `401`.
- The frontend never sends a trusted user id for authorization.

JWT method depends on the owner-chosen Supabase project:

- New projects: verify asymmetric tokens with the project JWKS URL.
- Legacy HS256 projects: follow current Supabase guidance; do not put the JWT secret in frontend env vars.
- Pin accepted algorithms. Do not accept `none` or an algorithm chosen only from the token header without an allow-list.

## 2. Authorization tests that must exist

- User A cannot read User B's profile, dashboard, progress, flashcards, or quiz attempts.
- User A cannot update User B's learning profile.
- A client cannot submit XP, streak, score, interval, ease factor, or `next_review_at`.
- Unpublished lessons and courses return 404.
- Achievement unlock has no client write endpoint.

## 3. RLS and database roles

- Enable RLS on application tables.
- Private rows use ownership policies.
- `quiz_answer_keys` is never publicly readable.
- If FastAPI uses a privileged role, treat RLS as defense in depth and still authorize in services.
- Never expose the service-role key, database password, or JWT secret to the browser.
- Frontend env vars may contain only the Supabase URL and publishable/anon key.

## 4. CORS and headers

- Local allow-list: `http://localhost:5173`
- Production allow-list: only the owner-approved frontend origin
- Never `allow_origins=["*"]` with credentials
- Cloudflare Pages `_headers` should set at least:
  - `X-Content-Type-Options: nosniff`
  - `Referrer-Policy: strict-origin-when-cross-origin`
  - `X-Frame-Options: DENY`
  - a conservative `Content-Security-Policy`
- Production uses HTTPS only

## 5. Validation and injection

Validate UUIDs, string lengths, enums, numeric ranges, pagination, request size, JSON schemas, and language pairs.

Use SQLAlchemy bound parameters. Do not concatenate untrusted input into SQL.

Do not render user-controlled HTML with `dangerouslySetInnerHTML`.

## 6. Rate limiting

Protect signup-adjacent traffic at Supabase, and protect FastAPI write endpoints such as lesson complete, flashcard review, and quiz submit.

Phase 1 proposal: in-memory limits on one Render instance. This is not reliable across multiple instances or after a restart. Document that limitation in deployment notes.

## 7. Secrets

- Commit `.env.example` only.
- `.env` is gitignored.
- Do not log tokens, passwords, reset links, or answer keys.
- Rotate any secret that is ever committed.

## 8. Account deletion

Until a delete endpoint is approved, operators follow the deletion order in `docs/DATABASE.md`. Shared catalog rows stay. Auth deletion uses a server-only admin credential after the owner has chosen the Supabase account.

## 9. Remote account safety

No GitHub, Supabase, Render, Cloudflare, Google, or email account is created or selected without the owner's explicit choice. Local documentation work does not need those accounts.

## 10. Dependency hygiene

Phase 1 adds lockfiles, pinned backend requirements, and a documented vulnerability check using free tools such as `npm audit` and `pip-audit`.
