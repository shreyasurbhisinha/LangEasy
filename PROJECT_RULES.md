# PROJECT_RULES.md
# LANGUAGE LEARNING PLATFORM
## Product Requirements, Architecture, API Contracts & Development Rules

**Document purpose:** Master product specification and mandatory development rulebook for Cursor.

**Release:** Phase 1 — MVP  
**Architecture:** React + FastAPI + PostgreSQL  
**AI integration:** Not permitted in Phase 1  
**Hosting budget:** ₹0 mandatory monthly hosting cost  
**Target audience:** Working professionals, students and busy learners.

---

# PART 1 — PRODUCT DEFINITION

## 1.1 Product vision

Build a modern, friendly language-learning platform that helps people learn a language in 5–10 minutes every day.

The platform should make learning enjoyable through:

- Short daily lessons.
- Vocabulary learning.
- Interactive flashcards.
- Mini quizzes.
- Spaced repetition.
- Progress tracking.
- Streaks and achievements.
- A cute animated learning companion.

The application should feel like a friendly daily learning habit rather than a traditional educational website.

## 1.2 Phase 1 supported languages

Target languages:
- English
- French
- German

Supported learning directions:

- English → French
- English → German
- French → English
- French → German
- German → English
- German → French

The user must select:
- Explanation language.
- Target language.
- Learning level.
- Daily learning goal.

Initially support A1 beginner content.

The database must support additional languages and levels without schema redesign.

## 1.3 Target users

- Working professionals.
- College students.
- People preparing for travel.
- People interested in learning a new language.
- Users who cannot dedicate an hour every day.

## 1.4 Core product principle

Every user should be able to open the application, complete a useful learning session, and make measurable progress within 5–10 minutes.

Retention and learning quality are more important than the number of features.

---

# PART 2 — FIXED TECHNOLOGY STACK

Cursor MUST follow this stack unless the project owner explicitly approves a change.

## 2.1 Frontend

| Requirement | Technology |
|---|---|
| Framework | React |
| Language | TypeScript |
| Build tool | Vite |
| Styling | Tailwind CSS |
| UI components | shadcn/ui |
| Routing | React Router |
| Server state | TanStack Query |
| Form management | React Hook Form |
| Validation | Zod |
| Icons | Lucide |
| Animations | Lottie or CSS |

Frontend deployment: Cloudflare Pages free tier.

Use a static SPA architecture.

Do not introduce Next.js or a separate Node.js backend.

## 2.2 Backend

| Requirement | Technology |
|---|---|
| Language | Python |
| Framework | FastAPI |
| Validation | Pydantic |
| ORM | SQLAlchemy 2.x |
| Migrations | Alembic |
| Database driver | psycopg |
| Testing | Pytest |
| HTTP testing | HTTPX |

Backend deployment: Render free web service.

Use a modular monolithic architecture.

Do not create microservices.

## 2.3 Database

PostgreSQL hosted on Supabase free tier.

Use:
- PostgreSQL UUID identifiers.
- SQLAlchemy models.
- Alembic migrations.
- Foreign-key constraints.
- Database indexes.
- Transactions.
- Row Level Security.

Do not use MongoDB, Firebase Firestore or SQLite as the production database.

SQLite may be used for isolated tests only if test coverage remains representative of PostgreSQL behavior.

## 2.4 Authentication

Use Supabase Auth.

Authentication methods:
- Email and password.
- Email verification.
- Password reset.
- Google OAuth if configured.

Frontend:
Use the official Supabase JavaScript client.

Backend:
Verify Supabase access tokens using the configured JWT verification method and trusted project configuration.

Never trust an arbitrary user ID supplied by the frontend.

The authenticated user's identity must come from the verified token.

## 2.5 Hosting

| Component | Service | Cost target |
|---|---|---|
| Frontend | Cloudflare Pages | Free tier |
| Backend | Render | Free tier |
| Database | Supabase PostgreSQL | Free tier |
| Authentication | Supabase Auth | Free tier |
| Repository | GitHub | Free tier |

Do not introduce a mandatory paid dependency.

Do not create, sign in to, or select a remote account without the project owner's explicit permission. Ask which GitHub, Supabase, Render, Cloudflare, Google OAuth, email, or other hosted account to use, and wait for that answer. Do not infer an account from the local machine or an existing browser session.

Free tiers have quotas, possible inactivity restrictions and reliability limitations. Verify the provider's current terms before deployment.

Do not assume zero cost means unlimited usage.

No production data may depend on the backend's local filesystem.

---

# PART 3 — HIGH-LEVEL ARCHITECTURE

## 3.1 Request flow

Browser
  |
  v
React + TypeScript
  |
  | Supabase authentication token
  v
FastAPI backend
  |
  | Verify JWT
  | Validate request
  | Check ownership and permissions
  v
Service layer
  |
  v
SQLAlchemy repositories
  |
  v
Supabase PostgreSQL

Supabase Auth manages authentication identities.

FastAPI manages application business logic.

PostgreSQL stores learning content and user progress.

The frontend must not directly perform privileged application operations.

## 3.2 Architectural rules

1. Routes must remain thin.
2. Business logic belongs in service classes/functions.
3. Database access must be organized.
4. Pydantic schemas validate all API input and output.
5. Authentication must be centralized.
6. Authorization must be checked for every private resource.
7. Database transactions must be used for multi-record operations.
8. No business logic should be duplicated in React and Python.
9. Learning algorithms must be independent of the UI.
10. Future AI functionality must remain separate from the core learning engine.

---

# PART 4 — DATABASE DESIGN

Use UUID primary keys unless there is a clear technical reason not to.

Use `TIMESTAMPTZ` for timestamps.

Store timestamps in UTC.

Use `DATE` for user-local learning activity dates.

Do not duplicate authentication credentials in application tables.

## 4.1 profiles

Stores application-level user information.

| Column | Type | Rules |
|---|---|---|
| id | UUID | PK, references auth.users.id |
| display_name | VARCHAR(80) | Nullable |
| timezone | VARCHAR(64) | Default UTC |
| created_at | TIMESTAMPTZ | Required |
| updated_at | TIMESTAMPTZ | Required |

Do not store passwords, access tokens or authentication secrets here.

## 4.2 languages

Stores supported languages.

| Column | Type | Rules |
|---|---|---|
| id | UUID | PK |
| code | VARCHAR(10) | Unique |
| name | VARCHAR(50) | Required |
| native_name | VARCHAR(50) | Required |
| is_active | BOOLEAN | Default true |
| created_at | TIMESTAMPTZ | Required |

Seed:
- en — English
- fr — French
- de — German

## 4.3 learning_profiles

Stores the user's learning preferences.

| Column | Type | Rules |
|---|---|---|
| id | UUID | PK |
| user_id | UUID | FK profiles.id, unique |
| explanation_language_id | UUID | FK languages.id |
| target_language_id | UUID | FK languages.id |
| level | VARCHAR(10) | Default A1 |
| daily_goal_minutes | SMALLINT | 5 or 10 |
| is_active | BOOLEAN | Default true |
| created_at | TIMESTAMPTZ | Required |
| updated_at | TIMESTAMPTZ | Required |

Constraint:
Explanation language and target language cannot be identical.

## 4.4 courses

| Column | Type | Rules |
|---|---|---|
| id | UUID | PK |
| title | VARCHAR(150) | Required |
| description | TEXT | Nullable |
| explanation_language_id | UUID | FK languages.id |
| target_language_id | UUID | FK languages.id |
| level | VARCHAR(10) | Required |
| sequence_number | INTEGER | Required |
| is_published | BOOLEAN | Default false |
| created_at | TIMESTAMPTZ | Required |

Add a unique constraint for the intended course sequence within a language pair and level.

## 4.5 lessons

| Column | Type | Rules |
|---|---|---|
| id | UUID | PK |
| course_id | UUID | FK courses.id |
| title | VARCHAR(150) | Required |
| description | TEXT | Nullable |
| content | JSONB | Structured lesson content |
| estimated_minutes | SMALLINT | Default 5 |
| sequence_number | INTEGER | Required |
| is_published | BOOLEAN | Default false |
| created_at | TIMESTAMPTZ | Required |
| updated_at | TIMESTAMPTZ | Required |

Content JSON must be validated against a documented schema before insertion.

Do not put user-specific progress inside lesson content.

## 4.6 vocabulary

| Column | Type | Rules |
|---|---|---|
| id | UUID | PK |
| language_id | UUID | FK languages.id |
| word | VARCHAR(150) | Required |
| pronunciation | VARCHAR(150) | Nullable |
| phonetic_text | VARCHAR(150) | Nullable |
| part_of_speech | VARCHAR(50) | Nullable |
| audio_url | TEXT | Nullable |
| created_at | TIMESTAMPTZ | Required |

Use an appropriate uniqueness constraint to prevent duplicate vocabulary entries.

## 4.7 vocabulary_translations

| Column | Type | Rules |
|---|---|---|
| id | UUID | PK |
| vocabulary_id | UUID | FK vocabulary.id |
| explanation_language_id | UUID | FK languages.id |
| translation | VARCHAR(250) | Required |
| example_sentence | TEXT | Nullable |
| example_translation | TEXT | Nullable |

Unique constraint:
`(vocabulary_id, explanation_language_id)`

## 4.8 lesson_vocabulary

Connects vocabulary to lessons.

| Column | Type | Rules |
|---|---|---|
| lesson_id | UUID | FK lessons.id |
| vocabulary_id | UUID | FK vocabulary.id |
| sequence_number | INTEGER | Required |

Composite primary key:
`(lesson_id, vocabulary_id)`

## 4.9 user_lesson_progress

| Column | Type | Rules |
|---|---|---|
| id | UUID | PK |
| user_id | UUID | FK profiles.id |
| lesson_id | UUID | FK lessons.id |
| status | VARCHAR(20) | not_started, in_progress, completed |
| current_step | INTEGER | Default 0 |
| completed_at | TIMESTAMPTZ | Nullable |
| created_at | TIMESTAMPTZ | Required |
| updated_at | TIMESTAMPTZ | Required |

Unique constraint:
`(user_id, lesson_id)`

Progress must be updated through backend business logic.

## 4.10 flashcard_review_states

One current scheduling record per user and vocabulary item.

| Column | Type | Rules |
|---|---|---|
| id | UUID | PK |
| user_id | UUID | FK profiles.id |
| vocabulary_id | UUID | FK vocabulary.id |
| repetitions | INTEGER | Default 0 |
| interval_days | INTEGER | Default 0 |
| ease_factor | NUMERIC(4,2) | Default 2.50 |
| next_review_at | TIMESTAMPTZ | Required |
| last_reviewed_at | TIMESTAMPTZ | Nullable |
| created_at | TIMESTAMPTZ | Required |
| updated_at | TIMESTAMPTZ | Required |

Unique constraint:
`(user_id, vocabulary_id)`

## 4.11 flashcard_review_history

| Column | Type | Rules |
|---|---|---|
| id | UUID | PK |
| user_id | UUID | FK profiles.id |
| vocabulary_id | UUID | FK vocabulary.id |
| rating | VARCHAR(20) | easy, got_it, difficult, forgot |
| reviewed_at | TIMESTAMPTZ | Required |
| previous_interval_days | INTEGER | Nullable |
| next_interval_days | INTEGER | Required |

This table is append-only from normal user operations.

## 4.12 quiz_questions

| Column | Type | Rules |
|---|---|---|
| id | UUID | PK |
| lesson_id | UUID | FK lessons.id |
| question_type | VARCHAR(30) | Required |
| question_text | TEXT | Required |
| question_data | JSONB | Required |
| explanation | TEXT | Nullable |
| sequence_number | INTEGER | Required |
| is_active | BOOLEAN | Default true |

Question types:
- multiple_choice
- matching
- fill_blank
- word_order
- translation

Correct answers must not be included in the normal public question response.

## 4.13 quiz_options

| Column | Type | Rules |
|---|---|---|
| id | UUID | PK |
| question_id | UUID | FK quiz_questions.id |
| option_text | TEXT | Required |
| sequence_number | INTEGER | Required |

Correct-answer data must be stored separately from publicly exposed options.

The backend must evaluate answers.

## 4.14 quiz_attempts

| Column | Type | Rules |
|---|---|---|
| id | UUID | PK |
| user_id | UUID | FK profiles.id |
| lesson_id | UUID | FK lessons.id |
| score | NUMERIC(5,2) | Required |
| total_questions | INTEGER | Required |
| correct_answers | INTEGER | Required |
| answers | JSONB | Validated result summary |
| attempted_at | TIMESTAMPTZ | Required |

Do not accept a score supplied by the frontend.

## 4.15 daily_activity

| Column | Type | Rules |
|---|---|---|
| id | UUID | PK |
| user_id | UUID | FK profiles.id |
| activity_date | DATE | User-local date |
| minutes_spent | INTEGER | Default 0 |
| lessons_completed | INTEGER | Default 0 |
| words_reviewed | INTEGER | Default 0 |
| xp_earned | INTEGER | Default 0 |
| created_at | TIMESTAMPTZ | Required |
| updated_at | TIMESTAMPTZ | Required |

Unique constraint:
`(user_id, activity_date)`

## 4.16 achievements

| Column | Type | Rules |
|---|---|---|
| id | UUID | PK |
| code | VARCHAR(50) | Unique |
| name | VARCHAR(100) | Required |
| description | TEXT | Required |
| xp_reward | INTEGER | Default 0 |
| is_active | BOOLEAN | Default true |

## 4.17 user_achievements

| Column | Type | Rules |
|---|---|---|
| id | UUID | PK |
| user_id | UUID | FK profiles.id |
| achievement_id | UUID | FK achievements.id |
| unlocked_at | TIMESTAMPTZ | Required |

Unique constraint:
`(user_id, achievement_id)`

## 4.18 Additional implementation rules

- Add indexes on foreign keys and frequently queried fields.
- Add database constraints for valid ranges.
- Use transactions for lesson completion and XP awarding.
- Use idempotency protection for reward operations.
- Avoid cascade deletion where it could unexpectedly remove important user data.
- Document account deletion behavior.
- Create migrations for every schema change.
- Never use production data as test fixtures.

---

# PART 5 — API SPECIFICATION

All backend APIs must use:

`/api/v1/`

All private endpoints require:

`Authorization: Bearer <supabase_access_token>`

The backend must verify the token before accessing user-specific data.

JSON is the default request and response format.

Use appropriate HTTP status codes.

## 5.1 Common response conventions

Successful response:

{
  "data": {},
  "message": "Success"
}

Error response:

{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "The supplied data is invalid",
    "details": []
  }
}

Never return stack traces, SQL errors, internal file paths or credentials.

Use pagination for list endpoints that may grow.

## 5.2 Authentication

Supabase Auth handles authentication.

Do not create a duplicate password authentication implementation in FastAPI.

FastAPI provides:

GET /api/v1/users/me

Returns authenticated user's application profile.

GET /api/v1/users/me/learning-profile

Returns learning preferences.

PUT /api/v1/users/me/learning-profile

Updates learning preferences.

Example request:

{
  "explanation_language_code": "en",
  "target_language_code": "fr",
  "level": "A1",
  "daily_goal_minutes": 5,
  "timezone": "Asia/Kolkata"
}

## 5.3 Languages

GET /api/v1/languages

Returns supported languages.

GET /api/v1/languages/pairs

Returns supported learning combinations with available published courses.

These endpoints may be public if they expose only public catalog data.

## 5.4 Dashboard

GET /api/v1/dashboard

Returns:

{
  "data": {
    "greeting_name": "Learner",
    "daily_goal_minutes": 5,
    "minutes_today": 2,
    "current_streak": 3,
    "longest_streak": 5,
    "total_words_learned": 25,
    "completed_lessons": 4,
    "flashcards_due": 8,
    "weekly_activity": []
  }
}

All values must be calculated from database records.

Do not return fabricated progress.

## 5.5 Courses

GET /api/v1/courses

Query parameters:
- target_language
- explanation_language
- level
- page
- page_size

GET /api/v1/courses/{course_id}

Returns course details and published lesson summaries.

## 5.6 Lessons

GET /api/v1/lessons/{lesson_id}

Returns published lesson content.

GET /api/v1/lessons/{lesson_id}/progress

Returns authenticated user's progress.

PUT /api/v1/lessons/{lesson_id}/progress

Request:

{
  "current_step": 2
}

The backend validates the step and updates progress.

POST /api/v1/lessons/{lesson_id}/complete

Completes the lesson after verifying the completion conditions.

Must:
- Verify lesson access.
- Verify required steps are completed.
- Update lesson progress.
- Award XP once.
- Update daily activity.
- Evaluate achievement eligibility.
- Perform operations transactionally.

Repeated requests must not award duplicate XP.

## 5.7 Vocabulary

GET /api/v1/vocabulary

Query parameters:
- language_code
- explanation_language_code
- search
- page
- page_size

GET /api/v1/vocabulary/{vocabulary_id}

Returns word, translation, pronunciation and examples.

## 5.8 Flashcards

GET /api/v1/flashcards/due

Returns due flashcards for the authenticated user.

Query parameters:
- limit

POST /api/v1/flashcards/{vocabulary_id}/review

Request:

{
  "rating": "difficult"
}

The backend must:
- Validate rating.
- Verify vocabulary access.
- Update review state.
- Append review history.
- Update activity statistics.
- Calculate next review time.

Never allow the frontend to submit `next_review_at`, interval or ease factor.

These are backend-owned values.

## 5.9 Quizzes

GET /api/v1/lessons/{lesson_id}/quiz

Returns active questions and safe public options.

Do not expose correct answers.

POST /api/v1/lessons/{lesson_id}/quiz/submit

Request:

{
  "answers": [
    {
      "question_id": "UUID",
      "answer": "UUID_OR_VALIDATED_VALUE"
    }
  ]
}

The backend evaluates answers.

Response:

{
  "data": {
    "attempt_id": "UUID",
    "score": 80,
    "correct_answers": 4,
    "total_questions": 5,
    "results": []
  }
}

The score and correctness must be calculated on the backend.

Prevent duplicate reward claims.

## 5.10 Progress

GET /api/v1/progress/summary

GET /api/v1/progress/weekly

GET /api/v1/progress/streak

GET /api/v1/progress/vocabulary

All progress must be scoped to the authenticated user.

## 5.11 Achievements

GET /api/v1/achievements

Returns active achievement definitions and the authenticated user's unlocked achievements.

Do not let the frontend unlock achievements directly.

## 5.12 Health

GET /health

Returns a minimal status response.

Do not expose environment variables, connection strings or internal infrastructure details.

---

# PART 6 — FRONTEND ROUTES

Public routes:

- /
- /login
- /signup
- /forgot-password
- /reset-password

Protected routes:

- /onboarding
- /dashboard
- /learn
- /lessons/:lessonId
- /flashcards
- /quiz/:lessonId
- /progress
- /profile
- /settings

Route guards must be implemented.

Authentication state must be handled safely.

Do not rely on frontend route protection as a replacement for backend authorization.

---

# PART 7 — SECURITY RULES

These are mandatory acceptance requirements.

## 7.1 Authentication

- Verify JWTs on every private backend endpoint.
- Verify token signature, expiry and trusted issuer/audience as appropriate to the selected Supabase token configuration.
- Use the authenticated identity from the verified token.
- Reject expired and invalid tokens.
- Never accept user identity from an untrusted request body.

## 7.2 Authorization

- Users can only access their own progress.
- Users can only modify their own learning profile.
- Users cannot manipulate another user's flashcards.
- Users cannot access another user's quiz attempts.
- Users cannot directly award themselves XP.
- Users cannot unlock achievements by editing frontend state.

Test all of these cases.

## 7.3 Row Level Security

Enable RLS on all user-owned tables accessible through Supabase client access.

Create explicit ownership policies.

Public catalog tables may have read-only public policies where appropriate.

Do not use unrestricted policies for private records.

If FastAPI connects using a privileged database role, do not assume RLS automatically applies to those requests. Enforce authorization in FastAPI and use an appropriately restricted database role where practical.

Never expose the service-role key to the browser.

## 7.4 CORS

Production CORS must allow only the actual frontend origin.

Do not use:

`allow_origins=["*"]`

Do not combine wildcard origins with credentialed requests.

## 7.5 Validation

Validate:
- UUIDs.
- String length.
- Enum values.
- Numeric ranges.
- Pagination limits.
- Request sizes.
- JSON structures.
- Language pairs.

Use SQLAlchemy parameterized queries.

Never concatenate untrusted input into SQL.

## 7.6 Rate limiting

Protect authentication-sensitive and abuse-prone endpoints.

Prefer a free, appropriately configured rate-limiting approach.

Document limitations of in-memory rate limiting in a single-instance free deployment.

Never describe in-memory limits as globally reliable across multiple instances.

## 7.7 Secrets

Use environment variables.

Create `.env.example` only.

Add `.env` to `.gitignore`.

Never commit real:
- Supabase service-role keys.
- Database credentials.
- JWT secrets.
- OAuth secrets.
- Access tokens.

Frontend variables must contain only values intended to be public.

## 7.8 Additional security

- Avoid unsafe HTML injection.
- Do not use `dangerouslySetInnerHTML` for user-controlled data.
- Configure security headers.
- Use HTTPS in production.
- Use safe exception handling.
- Do not log authentication tokens.
- Do not expose private user data in logs.
- Keep dependencies updated.
- Run dependency vulnerability checks.
- Implement safe password-reset handling through Supabase.

---

# PART 8 — UI/UX RULES

Visual direction:

- Modern.
- Friendly.
- Minimal.
- Playful.
- Soft colors.
- Rounded cards.
- Clear typography.
- Subtle animation.
- Strong visual hierarchy.

The character should make the application memorable but must not distract from learning.

Prioritize mobile responsiveness.

Every screen must support:
- Loading.
- Error.
- Empty.
- Success states.

Use accessible labels and keyboard navigation.

Avoid unnecessary animations and large media files.

---

# PART 9 — DEVELOPMENT PHASES

Cursor must implement the project in the following order.

Do not skip phases.

Do not begin the next phase until the previous phase passes its acceptance criteria.

## PHASE 0 — REPOSITORY AND ARCHITECTURE

Objectives:

- Inspect existing repository.
- Confirm dependencies and tools.
- Create project architecture.
- Finalize database ER diagram.
- Finalize API contract.
- Create development checklist.
- Identify security requirements.
- Identify free-tier limitations.

Deliverables:

- Repository structure.
- Architecture document.
- Database relationship diagram.
- API specification.
- Development checklist.

Acceptance criteria:

- Architecture follows this document.
- No paid service is introduced.
- No AI integration is introduced.
- All major database entities are identified.

Do not implement the entire application in this phase.

## PHASE 1 — PROJECT FOUNDATION

Objectives:

- Initialize React/Vite frontend.
- Initialize FastAPI backend.
- Configure TypeScript strict mode.
- Configure environment variables.
- Configure PostgreSQL connection.
- Configure SQLAlchemy.
- Configure Alembic.
- Configure logging.
- Add health endpoint.
- Add linting and formatting.
- Add basic tests.

Deliverables:

- Running frontend.
- Running backend.
- Working database connection.
- Initial migration.
- `.env.example` files.
- README.

Acceptance criteria:

- Both applications run locally.
- Database migrations execute successfully.
- Health endpoint works.
- No secrets are committed.
- Basic tests pass.

## PHASE 2 — AUTHENTICATION AND USER PROFILES

Objectives:

- Supabase project setup.
- Signup.
- Login.
- Logout.
- Email verification.
- Password reset.
- Backend JWT verification.
- Protected frontend routes.
- User profile management.
- Learning profile management.
- Initial RLS policies.

Acceptance criteria:

- A user can register and log in.
- Invalid tokens are rejected.
- User A cannot read User B's profile.
- User A cannot modify User B's preferences.
- Authentication survives normal page refreshes through the supported Supabase client flow.
- No credentials are exposed.

## PHASE 3 — LANGUAGE AND CONTENT MANAGEMENT

Objectives:

- Seed supported languages.
- Seed language combinations.
- Create courses.
- Create lessons.
- Create vocabulary.
- Create translations.
- Create lesson-vocabulary relationships.
- Build course and lesson APIs.
- Build content retrieval frontend.

Start with a small, manually reviewed A1 content library.

Acceptance criteria:

- Users can view supported languages.
- Users can select valid language combinations.
- Users can browse published courses.
- Users can open published lessons.
- Unpublished lessons are not exposed.
- Translations are correctly associated with language pairs.

## PHASE 4 — ONBOARDING AND DASHBOARD

Objectives:

- Language selection.
- Explanation language selection.
- Daily goal selection.
- Timezone selection.
- Dashboard.
- Daily goal display.
- Due flashcard count.
- Initial progress summary.

Acceptance criteria:

- Onboarding saves preferences to PostgreSQL.
- A returning user sees saved preferences.
- Dashboard data comes from the backend.
- Users cannot see another user's dashboard.
- Empty states work correctly.

## PHASE 5 — CORE LEARNING ENGINE

Objectives:

- Daily learning sessions.
- Lesson step progression.
- Vocabulary presentation.
- Grammar explanations.
- Lesson resume.
- Lesson completion.
- Backend completion validation.

Acceptance criteria:

- Users can complete a structured lesson.
- Incomplete lessons cannot be marked complete.
- Progress persists after page refresh.
- Completion does not duplicate rewards.
- Learning content is served from PostgreSQL.

## PHASE 6 — FLASHCARDS AND SPACED REPETITION

Objectives:

- Due flashcard retrieval.
- Flashcard flip interaction.
- Easy/Got it/Difficult/Forgot ratings.
- Scheduling algorithm.
- Review history.
- Next review calculation.

Acceptance criteria:

- Review state is stored in PostgreSQL.
- Backend calculates scheduling.
- Difficult and forgotten cards return sooner.
- Easy cards receive longer intervals.
- Duplicate or invalid submissions are handled safely.
- Algorithm unit tests pass.

## PHASE 7 — QUIZZES

Objectives:

- Multiple choice.
- Matching.
- Fill in the blank.
- Word ordering.
- Translation questions.
- Answer validation.
- Score calculation.
- Attempt history.
- Explanations.

Acceptance criteria:

- Correct answers are not exposed in question retrieval.
- Backend calculates scores.
- Invalid answers are rejected.
- Attempts are stored correctly.
- Users cannot manipulate scores through browser requests.

## PHASE 8 — PROGRESS AND GAMIFICATION

Objectives:

- Daily activity.
- XP.
- Current streak.
- Longest streak.
- Weekly progress.
- Achievements.
- Completion celebrations.

Acceptance criteria:

- XP is awarded by backend logic.
- Rewards cannot be repeatedly claimed.
- Timezone rules are respected.
- Daily activity is recorded consistently.
- Achievement unlocking is server-controlled.

## PHASE 9 — ANIMATED LEARNING COMPANION

Objectives:

- Create character component.
- Idle state.
- Happy state.
- Thinking state.
- Encouraging state.
- Celebrating state.
- Predefined contextual messages.

Acceptance criteria:

- Character responds to learning events.
- No AI API is called.
- No unnecessary heavy dependencies are added.
- Animations work on mobile.
- Reduced-motion accessibility is respected.

## PHASE 10 — SECURITY AND QUALITY REVIEW

Perform a complete review of:

- JWT verification.
- Authorization.
- RLS policies.
- Database constraints.
- CORS.
- Input validation.
- Rate limiting.
- Secrets management.
- Error handling.
- Logging.
- Dependency vulnerabilities.
- User data isolation.

Run automated tests.

Acceptance criteria:

- No known critical or high-severity security issue remains unresolved.
- Cross-user access tests pass.
- Authentication tests pass.
- Important business logic tests pass.
- Frontend tests pass.
- No secrets are exposed.

## PHASE 11 — DEPLOYMENT

Objectives:

- Deploy frontend to Cloudflare Pages.
- Deploy backend to Render free tier.
- Configure Supabase production database.
- Configure environment variables.
- Configure production CORS.
- Run production migrations.
- Seed production content safely.
- Verify application functionality.

Acceptance criteria:

- Public application loads.
- Authentication works.
- Dashboard works.
- Lessons work.
- Flashcards work.
- Quizzes work.
- Progress works.
- Health endpoint works.
- Cold-start behavior is handled.
- No paid mandatory service is required.

## PHASE 12 — BETA RELEASE

Invite 20–50 initial users.

Measure:

- Signup completion.
- Onboarding completion.
- First lesson completion.
- Daily active learners.
- Seven-day retention.
- Average learning session duration.
- Flashcard usage.
- Quiz completion.
- User feedback.

Do not introduce AI simply because it is technically possible.

Use actual feedback to determine what should be built next.

---

# PART 10 — FUTURE PHASES

These features are not part of Phase 1.

## Phase 2 — AI tutor

Potential features:
- Grammar explanations.
- Personalized practice.
- AI conversation.
- Mistake explanations.

AI must be introduced behind an independent service layer with usage limits and cost controls.

## Phase 3 — Adaptive learning

- Weak-area detection.
- Personalized lessons.
- Dynamic revision scheduling.
- Learning recommendations.

## Phase 4 — Voice learning

- Speech-to-text.
- Pronunciation feedback.
- Speaking exercises.
- Conversational practice.

## Phase 5 — Product expansion

- Additional languages.
- Intermediate and advanced levels.
- Offline support.
- Mobile application.
- Optional supporter payments.

---

# PART 11 — COST CONTROL RULES

The initial application must not require a monthly subscription.

Mandatory requirements:

- No LLM APIs.
- No paid email provider unless explicitly approved.
- No paid analytics provider.
- No paid file storage.
- No paid background worker.
- No paid monitoring.
- No paid database.
- No paid frontend hosting.
- No paid backend hosting.

Use free tiers within their published limitations.

Keep database size and connection usage low.

Avoid unnecessary polling.

Use static assets where possible.

Do not store persistent data on Render's ephemeral filesystem.

Document manual database export and backup instructions.

Before deployment, verify the providers' current free-tier limits and acceptable-use terms.

If a free tier is no longer available, stop and propose alternatives rather than silently selecting a paid plan.

---

# PART 12 — REQUIRED PROJECT STRUCTURE

Use the following structure as the starting point.

language-platform/
|
|-- frontend/
|   |-- src/
|   |   |-- app/
|   |   |-- components/
|   |   |-- features/
|   |   |-- pages/
|   |   |-- hooks/
|   |   |-- services/
|   |   |-- types/
|   |   |-- lib/
|   |   |-- utils/
|   |-- public/
|   |-- package.json
|   |-- .env.example
|
|-- backend/
|   |-- app/
|   |   |-- main.py
|   |   |-- core/
|   |   |-- api/
|   |   |-- models/
|   |   |-- schemas/
|   |   |-- repositories/
|   |   |-- services/
|   |   |-- utils/
|   |-- migrations/
|   |-- tests/
|   |-- scripts/
|   |-- requirements.txt
|   |-- .env.example
|
|-- docs/
|   |-- ARCHITECTURE.md
|   |-- DATABASE.md
|   |-- API.md
|   |-- SECURITY.md
|   |-- DEPLOYMENT.md
|
|-- PROJECT_RULES.md
|-- README.md
|-- .gitignore

Cursor may adjust the structure if justified, but must document the reason.

---

# PART 13 — CURSOR EXECUTION RULES

This document is authoritative.

Whenever Cursor is asked to implement a feature:

1. Read this document first.
2. Identify the relevant phase.
3. Check existing implementation before creating files.
4. Follow the specified stack.
5. Follow the API contracts.
6. Follow the database schemas.
7. Follow security rules.
8. Write tests.
9. Run tests.
10. Update documentation.
11. Update the development checklist.

Do not independently redesign the architecture.

Do not introduce features outside the current phase.

Do not implement future AI functionality during Phase 1.

Do not silently modify database schemas or API response formats.

If a change is necessary, explain:
- What must change.
- Why it must change.
- Which existing components are affected.
- Whether a migration is required.
- Whether backward compatibility is affected.

Wait for project-owner approval for major changes.

At the end of each phase, provide:

- Completed features.
- Files created or modified.
- Database changes.
- APIs implemented.
- Tests executed.
- Test results.
- Security checks completed.
- Remaining issues.
- Next phase recommendation.

Never claim completion without verification.

---

# FINAL PRODUCT REQUIREMENT

Build a lightweight, friendly, secure and genuinely useful language-learning platform.

The core learning experience must work without AI.

The application must be modular enough to add AI later.

The platform must be suitable for a small initial beta using free-tier hosting without mandatory recurring infrastructure costs.

The most important success metric is simple:

A busy person should be able to open the application, learn something useful in five minutes, and want to return tomorrow.
