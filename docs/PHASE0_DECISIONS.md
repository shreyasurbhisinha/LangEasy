# Phase 0 findings and decisions awaiting approval

This document records the repository inspection, conflicts, missing requirements, and proposed defaults. Phase 1 must not start until the project owner approves or revises these decisions.

Remote accounts are out of scope for Phase 0. GitHub, Supabase, Render, Cloudflare, Google OAuth, and email providers will be configured only after the owner names the account to use.

## 1. Repository inspection

| Check | Result |
|---|---|
| Workspace path | `c:\Users\Shreya Sinha\Downloads\langeasy` |
| Existing application code | None. The folder was empty at the start of Phase 0. |
| `PROJECT_RULES.md` in the repo | It was not present. The owner supplied the full text in chat; it is now stored in the repo. |
| Dedicated Git repository | No. `git rev-parse --show-toplevel` resolved to `C:/Users/Shreya Sinha`, the user home directory. |
| Remote | The home-directory Git repo reports `origin/main`. That remote must not be used for this project. |
| Node.js | v24.12.0 |
| npm | 10.8.3 |
| Yarn | 1.22.22 |
| Python | 3.13.9 and 3.14.3 |
| Git | 2.46.0 |
| `psql` | Not on PATH |
| Docker | Not installed |
| pnpm | Not installed |

Phase 0 therefore creates documentation and repository conventions only. It does not initialize React, FastAPI, Alembic, or any hosted service.

### Structure adjustment

`PROJECT_RULES.md` shows the root folder as `language-platform/`. The actual workspace is `langeasy/`. The internal layout stays the same. The folder is not renamed unless the owner asks.

Phase 0 also adds:

- `docs/DEVELOPMENT_CHECKLIST.md`
- `docs/PHASE0_DECISIONS.md`
- `.cursor/rules/remote-accounts.mdc`

`frontend/` and `backend/` application scaffolding is deferred to Phase 1.

## 2. Local tooling gaps

These gaps do not block Phase 0. They do affect Phase 1.

1. There is no dedicated Git repository in `langeasy`. A local `git init` should happen only after the owner agrees, and a GitHub remote should be added only after the owner names the GitHub account and repository.
2. PostgreSQL client tools are not on PATH. Phase 1 needs either a local PostgreSQL install or a Supabase project. Creating a Supabase project requires owner approval of the Supabase account.
3. Docker is unavailable, so local Postgres-in-Docker is not currently an option.
4. The machine has Python 3.13 and 3.14. Render's supported runtime versions must be checked in Phase 1, then pinned. Do not assume 3.14 is accepted by the host.

## 3. Conflicts

### C1. Home-directory Git repo

The project currently sits inside a Git repository rooted at the user home folder. Committing from this workspace could expose unrelated personal files. This project needs its own repository in `langeasy`. Creating or connecting a GitHub remote still requires the owner to choose the account.

### C2. Email verification vs free-tier email

The product requires email verification and password reset. The rules also forbid a paid email provider unless approved.

Current Supabase Auth behavior, checked against Supabase docs in December 2026:

- Built-in email is not for production.
- Built-in email sends only to organization team-member addresses.
- Built-in email is limited to 2 messages per hour.
- Custom SMTP can be configured on the free plan, but that still means choosing an email provider and account.

A 20–50 user beta cannot rely on built-in Supabase email. This needs an owner decision before Phase 2.

**Owner decision (20 Dec 2026):** Use custom SMTP on a free provider. Ask which provider and account to use before any email or Supabase setup. Do not use built-in Supabase mail for real users.

### C3. RLS vs FastAPI database access

The rules require RLS and also require FastAPI to own business logic. A privileged Postgres role bypasses RLS. The proposed design is:

- FastAPI is the only application writer.
- The browser uses Supabase only for Auth.
- RLS is still enabled so leaked anon/authenticated PostgREST access cannot read private rows.
- FastAPI enforces ownership even if the database role bypasses RLS.
- The service-role key never goes to the frontend.

### C4. JWT verification method is unspecified

The rules say to use the configured Supabase JWT verification method. New Supabase projects typically sign access tokens with asymmetric keys and publish a JWKS URL. Legacy projects may still use HS256. The verification method can be finalized only after the owner chooses a Supabase project.

Proposed default for a new project: verify ES256/RS256 via JWKS, with issuer, audience `authenticated`, expiry, and `sub`. Do not put a JWT secret in the frontend.

### C5. Render free tier vs production wording

Phase 11 deploys to Render free. Render's own free-tier docs say free web services are not intended for production. The product rules already accept free-tier limits for a small beta. Cold starts of about one minute, 15-minute idle spin-down, and 750 instance hours per month must be treated as product constraints.

### C6. Correct answers have no table

The rules say correct-answer data must be stored separately from public quiz options, but the schema lists only `quiz_questions` and `quiz_options`. A private answer-key table is required. See proposed addition `quiz_answer_keys`.

### C7. XP and idempotency have no ledger

Lesson completion, quizzes, and achievements must award XP once. `daily_activity.xp_earned` is a daily aggregate, not an idempotency record. A `reward_events` table is proposed.

### C8. Study time has no trusted source

The dashboard must show `minutes_today`, but no API records minutes, and client timers are untrusted. A measurement rule is required. See decision D6.

### C9. PART 9 and PART 10 reuse phase numbers

Development Phase 2 is authentication. Future Phase 2 is the AI tutor. Documentation and conversation should say "Development Phase 2" or "Future AI tutor" to avoid mixing them.

### C10. `PUT /learning-profile` writes two tables

The example body includes `timezone`, which lives on `profiles`, plus learning fields that live on `learning_profiles`. The endpoint should update both in one transaction.

## 4. Missing requirements

| ID | Gap | Why it matters |
|---|---|---|
| M1 | Lesson `content` JSON schema | Completion rules depend on steps. |
| M2 | Quiz `question_data` and answer payload schemas | Public payloads must hide answers; submit payloads must be valid per type. |
| M3 | When flashcard states are created | Due counts and reviews need a starting point. |
| M4 | Definition of `total_words_learned` | Dashboard values must come from real records. |
| M5 | XP amounts | Rewards cannot be implemented without numbers. |
| M6 | Streak qualification | A day needs a clear success rule. |
| M7 | Achievement catalog | Seed data is unspecified. |
| M8 | Spaced-repetition mapping for four ratings | `ease_factor` implies SM-2, but ratings are custom. |
| M9 | Profile bootstrap | `profiles.id` must match `auth.users.id`. |
| M10 | Account deletion behavior | Required by schema rules; no endpoint is specified. |
| M11 | Whether catalog endpoints require auth | Courses, lessons, vocabulary, and quizzes are unspecified. |
| M12 | Quiz retakes and first-pass rewards | Duplicate reward claims must be defined. |
| M13 | Pagination defaults | List endpoints need page size limits. |
| M14 | Audio strategy | `audio_url` exists, but paid file storage is forbidden. |
| M15 | A1 content inventory | Lesson count, topics, and review process are unspecified. |
| M16 | Display name collection | Greeting uses a name; signup fields are unspecified. |
| M17 | Local learning date vs UTC | Streaks depend on `profiles.timezone`. |
| M18 | Unpublished content access | Must be denied even if a UUID is guessed. |
| M19 | Matching-pair public IDs | Pair answers need stable IDs that do not reveal correctness. |
| M20 | Google OAuth | Optional; needs an owner-chosen Google account later. |

## 5. Proposed defaults for approval

These defaults stay inside the existing stack. Schema additions are listed because the original tables cannot satisfy the written rules without them.

### D1. Access model

- Public: `/health`, `GET /api/v1/languages`, `GET /api/v1/languages/pairs`.
- Authenticated: every other `/api/v1` endpoint, including catalog, lessons, vocabulary, and quizzes.
- Frontend route guards are UX only.

### D2. Schema additions

Add:

1. `quiz_answer_keys` — private correct answers, never returned by `GET .../quiz`.
2. `reward_events` — append-only XP/reward ledger with a unique idempotency key.

No other tables are proposed for Phase 1.

### D3. Profile bootstrap

On the first verified request to `GET /api/v1/users/me`, create `profiles` with `id = token.sub` if missing. `display_name` stays null until the user sets it. Greeting falls back to `Learner`.

### D4. One active learning profile

Phase 1 keeps one `learning_profiles` row per user. Changing language pair updates that row. Progress remains stored per lesson and vocabulary item, so old-pair history is retained.

### D5. Lesson content schema

Each lesson `content` object:

```json
{
  "schema_version": 1,
  "steps": [
    { "id": "intro", "type": "intro", "title": "Greetings", "body": "..." },
    { "id": "vocab", "type": "vocabulary", "vocabulary_ids": ["..."] },
    { "id": "grammar", "type": "grammar", "title": "...", "body": "...", "examples": [] },
    { "id": "practice", "type": "practice", "prompt": "..." },
    { "id": "summary", "type": "summary", "body": "..." }
  ]
}
```

Allowed step types: `intro`, `vocabulary`, `grammar`, `practice`, `summary`.

Completion requires `current_step` to have reached the last step. The backend, not the client, decides completion.

### D6. Minutes studied

Do not accept client-reported minutes.

Credit minutes from backend events, capped by the daily goal plus a small extra allowance:

- Lesson completion: `lessons.estimated_minutes`, once per lesson.
- Quiz submit: 2 minutes, once per lesson per local day.
- Flashcard review session: 1 minute per 5 reviewed cards, capped at 10 minutes per local day.

This is approximate by design. It is measurable, server-owned, and enough for a 5–10 minute habit loop.

### D7. Words learned

`total_words_learned` = count of distinct vocabulary items that appear in lessons the user has completed.

### D8. Flashcard creation

When a lesson is completed, create missing `flashcard_review_states` for that lesson's vocabulary with `next_review_at = now()`. New cards are immediately due.

### D9. Spaced repetition

Use SM-2 style scheduling in the backend:

| Rating | Quality | Effect |
|---|---|---|
| forgot | 1 | repetitions = 0, interval = 0, due in 10 minutes, ease -= 0.20 |
| difficult | 3 | shorter interval, ease -= 0.15, due in 1 day if interval was 0 |
| got_it | 4 | standard SM-2 interval growth |
| easy | 5 | longer interval, ease += 0.15 |

Clamp ease factor to `[1.30, 2.80]`. Ignore duplicate reviews of the same card within 10 seconds.

### D10. XP

| Event | XP | Idempotency key |
|---|---|---|
| First lesson completion | 20 | `lesson_complete:{user_id}:{lesson_id}` |
| First quiz pass at score >= 70 | 10 | `quiz_pass:{user_id}:{lesson_id}` |
| Flashcard review | 1 | `flashcard_review:{history_id}` |
| Achievement unlock | achievement `xp_reward` | `achievement:{user_id}:{achievement_id}` |

Retaking a quiz stores a new attempt and does not award the pass bonus again.

### D11. Streaks

A local date counts if `daily_activity` for that date has `minutes_spent >= daily_goal_minutes` or `lessons_completed >= 1`.

Current streak is consecutive qualifying local dates ending today or yesterday. Longest streak is the maximum historical run. Timezone comes from `profiles.timezone`.

### D12. Achievements to seed

- `first_lesson` — Complete your first lesson
- `streak_3` — Learn 3 days in a row
- `streak_7` — Learn 7 days in a row
- `words_25` — Learn 25 words
- `quiz_first_pass` — Pass your first quiz

Unlocking is server-only.

### D13. Quiz public vs private data

`GET /quiz` returns question text, type, public `question_data`, and options with IDs. It omits `quiz_answer_keys` and explanations.

`POST /quiz/submit` grades on the server and may then return correctness, explanations, and the correct answer for review.

### D14. Pagination

- Default `page=1`, `page_size=20`
- Maximum `page_size=50`
- Flashcards `limit` default 20, maximum 50

### D15. Audio

Phase 1 stores optional `audio_url` and `phonetic_text`. If no free reviewed audio URL exists, the UI uses browser speech synthesis. No paid storage and no uploaded audio bucket.

### D16. Account deletion

No public delete endpoint in the first implementation slice. Document the intended behavior now:

1. Delete or anonymize application rows owned by the user.
2. Delete the Supabase Auth user with a server-only admin credential.
3. Do not cascade-delete shared catalog content.

The actual endpoint can land in Development Phase 2 or Phase 10 after the owner approves the flow. Until then, deletion is a documented manual operator procedure.

### D17. Content library for Phase 3

Proposed starter library, still subject to owner review:

- 6 language pairs
- 1 published A1 course per pair
- 6 lessons per course
- About 8–12 vocabulary items per lesson
- Manually reviewed translations and quiz items

### D18. JWT and CORS

- Verify signature, expiry, issuer, audience, and `sub`.
- Local CORS: `http://localhost:5173`
- Production CORS: only the owner-approved frontend origin, after that account exists.

### D19. Rate limiting

Use in-memory limits on a single Render instance for auth-adjacent and write-heavy endpoints. Document that this is not globally reliable.

### D20. Tests

Use PostgreSQL for repository and API tests whenever a database is available. SQLite is not the default, because UUID, JSONB, and constraint behavior would drift.

## 6. Decisions that need the owner

Owner reply on 20 Dec 2026: "k go ahead" after the email recommendation. Recorded as:

- Email strategy: custom SMTP later; ask which free provider and account before setup.
- Catalog access: languages public; courses, lessons, vocabulary, and quizzes authenticated.
- Remaining Phase 0 defaults in section 5: accepted so Phase 1 can start.
- Remote accounts: still blocked until the owner names each account.

Still ask at setup time:

1. Which GitHub account and repository to use, before any remote is added.
2. Which Supabase account and project to use, before any hosted database or Auth project is created.
3. Which free SMTP provider and account to use, before Phase 2 email delivery.
4. Which Render and Cloudflare accounts to use, before deployment.

## 7. Phase 0 acceptance check

| Criterion | Status |
|---|---|
| Architecture follows `PROJECT_RULES.md` | Proposed in `docs/ARCHITECTURE.md` |
| No paid service introduced | Yes |
| No AI integration introduced | Yes |
| Major database entities identified | Yes, including two proposed supporting tables |
| Application implementation started | Yes, Phase 1 foundation after owner approval |
| Remote accounts created | No |
