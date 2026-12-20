# Architecture

Phase 1 MVP. React SPA, FastAPI modular monolith, Supabase Auth, Supabase PostgreSQL. No AI services.

This document follows `PROJECT_RULES.md`. Proposed defaults that still need owner approval are listed in `docs/PHASE0_DECISIONS.md`.

## 1. System context

```text
Learner browser
    |
    |  static assets
    v
Cloudflare Pages  --->  React + TypeScript SPA
    |
    |  1. Supabase Auth (email/password, optional Google)
    |  2. HTTPS JSON + Bearer access token
    v
Render free web service  --->  FastAPI
    |
    |  verify JWT, authorize, run business logic
    v
Supabase PostgreSQL
```

Supabase Auth owns identities, sessions, email verification, and password reset.

FastAPI owns learning rules, progress, scoring, XP, streaks, and achievements.

PostgreSQL owns catalog content and user progress.

The frontend never writes privileged application data through the Supabase database APIs.

## 2. Runtime responsibilities

| Layer | Responsibility | Must not do |
|---|---|---|
| React SPA | Screens, routing, forms, local UI state, token attachment | Score quizzes, schedule flashcards, award XP, trust its own user id |
| Supabase JS client | Sign up, sign in, session refresh, password reset | Query private application tables |
| FastAPI routes | Parse HTTP, call services, return envelopes | Contain learning algorithms or SQL |
| Services | Use cases, transactions, authorization decisions | Know about React or CSS |
| Repositories | SQLAlchemy persistence | Decide rewards or correctness |
| PostgreSQL | Constraints, indexes, RLS, durable storage | Store passwords or access tokens |
| Learning engine | Lesson completion, SRS, quiz grading, streaks | Call an LLM or external AI API |

## 3. Backend module map

```text
backend/app/
  main.py                 FastAPI app factory, CORS, headers, exception handlers
  core/                   settings, logging, security, database session, rate limits
  api/v1/                 thin route modules
  schemas/                Pydantic request/response models
  services/               use cases
  repositories/           persistence
  models/                 SQLAlchemy models
  learning/               SRS, quiz grading, streak math, independent of HTTP and UI
  utils/
```

`learning/` is the future-proof core. A later AI tutor must call this engine or sit beside it. It must not be mixed into lesson completion or scoring.

## 4. Frontend module map

```text
frontend/src/
  app/                    router, providers, guards
  pages/                  route screens
  features/               auth, onboarding, lessons, flashcards, quizzes, progress
  components/             shared UI, including the later companion
  hooks/
  services/               API client and Supabase auth client
  types/
  lib/
  utils/
```

TanStack Query owns server state. React Hook Form + Zod own forms. Zustand or similar global stores are not required for Phase 1.

## 5. Request flow

1. The SPA reads the current Supabase session.
2. Private API calls send `Authorization: Bearer <access_token>`.
3. FastAPI verifies the JWT with the project's configured method.
4. The verified `sub` claim becomes the only user id.
5. Pydantic validates the body and query.
6. The service checks ownership and catalog visibility.
7. Repositories run parameterized SQLAlchemy statements.
8. Multi-row writes commit in one transaction.
9. The route returns `{ "data": ..., "message": "Success" }` or the standard error envelope.

## 6. Authentication architecture

- Browser: official Supabase JavaScript client.
- Session persistence: Supabase client refresh flow, so a normal page reload keeps the user signed in.
- Backend: centralized dependency that rejects missing, expired, or invalid tokens.
- Identity: `sub` from the verified token.
- Profile bootstrap: first `GET /api/v1/users/me` creates `profiles` if needed.

JWT details depend on the Supabase project the owner later chooses. For a new project, the expected method is JWKS verification of asymmetric tokens. See `docs/SECURITY.md`.

## 7. Authorization architecture

Every private resource is loaded by both resource id and authenticated user id.

Examples:

- Lesson progress: `user_id = current_user AND lesson_id = :lesson_id`
- Flashcard review: state row must belong to `current_user`
- Quiz submit: lesson must be published and available to the user's learning profile
- Dashboard: all aggregates filter by `current_user`

Guessing another user's UUID must return 404 or 403 without leaking that the row exists when the row is private.

## 8. Data access

- SQLAlchemy 2.x sessions, one request-scoped session.
- Alembic for every schema change.
- Runtime connections use a least-privilege database role where practical.
- Migrations may use a more privileged role.
- RLS remains enabled as defense in depth.
- No production reliance on Render's local disk.

## 9. Learning engine boundaries

| Engine | Input | Output |
|---|---|---|
| Lesson progress | current step, lesson schema | validated next progress |
| Lesson completion | progress, lesson schema | completion + reward intent |
| Quiz grader | public answers + private keys | score and per-question results |
| SRS scheduler | rating + current state | next interval, ease, due time |
| Activity/streak | events + timezone + goal | daily totals and streak values |
| Achievements | progress snapshot | newly unlocked codes |

The UI may display these results. It may not recompute them as the source of truth.

## 10. Environments

| Environment | Frontend | Backend | Database/Auth |
|---|---|---|---|
| Local | Vite dev server | Uvicorn | Local PostgreSQL or an owner-approved Supabase project |
| Production | Cloudflare Pages | Render free web service | Owner-approved Supabase project |

No hosted environment will be created until the owner names the accounts.

## 11. Cross-cutting concerns

- Logging: request id, route, status, latency. Never tokens, passwords, or full answer keys.
- Errors: stable codes, no stack traces to clients.
- CORS: explicit origins only.
- Rate limits: in-memory, single instance, documented as such.
- Health: `GET /health` returns a minimal status object.
- Cold start: the SPA must show a waking-up state when Render is spinning up.

## 12. Explicit non-goals for Phase 1

- AI tutor, adaptive recommendations, speech scoring
- Microservices, Next.js, a Node backend
- Paid email, analytics, storage, workers, or monitoring
- Direct browser writes to application tables
- Offline-first sync
- Native mobile apps
