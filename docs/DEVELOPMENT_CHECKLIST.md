# Development checklist

Work proceeds in the order defined by `PROJECT_RULES.md`. A later phase starts only after the previous phase meets its acceptance criteria.

Remote account setup is blocked until the owner names the account.

## Phase 0 — Repository and architecture

- [x] Inspect the existing repository
- [x] Confirm local tools
- [x] Record that the folder is not its own Git repository
- [x] Write architecture document
- [x] Write database ER diagram and constraints
- [x] Write API contract
- [x] Write security requirements
- [x] Write free-tier and deployment notes
- [x] Write this checklist
- [x] Identify conflicts and missing requirements
- [x] Record the remote-account permission rule
- [x] Owner approval of the proposed design
- [x] Owner decisions on email, schema additions, and reward rules

Phase 0 does not initialize the applications.

## Phase 1 — Project foundation

- [x] Ask which GitHub account and repository to use before any remote is added
- [x] GitHub remote set to `https://github.com/shreyasurbhisinha/LangEasy.git`
- [x] Local database: PostgreSQL 18 is installed locally; do not create a Supabase project unless the owner names that account
- [x] Initialize React + Vite + TypeScript strict frontend
- [x] Initialize FastAPI backend
- [x] Add `.env.example` files and keep `.env` ignored
- [x] Configure SQLAlchemy and Alembic
- [x] Add structured logging
- [x] Add `GET /health`
- [x] Add linting, formatting, and basic tests
- [x] Confirm both apps run locally
- [x] Confirm migrations run
- [x] Confirm no secrets are committed

## Phase 2 — Authentication and profiles

- [x] Ask which Supabase account and project to use
- [x] Owner named Supabase project `etcmjjlykoujmuyfnrfk`
- [x] Owner provided the publishable/anon key
- [x] Ask whether Google OAuth is wanted, and which Google account owns it
- [x] Owner enabled Google sign-in on Supabase project `etcmjjlykoujmuyfnrfk`
- [ ] Ask how verification and reset email will be sent
- [x] Signup, login, logout, verification, password reset screens
- [x] Backend JWT verification
- [x] Protected frontend routes
- [x] Profile and learning-profile APIs
- [x] Initial RLS policies
- [x] Cross-user access tests

## Phase 3 — Language and content

- [x] Seed languages
- [x] Seed reviewed A1 courses, lessons, vocabulary, translations
- [x] Course and lesson APIs
- [x] Content retrieval UI
- [x] Unpublished content stays hidden

## Phase 4 — Onboarding and dashboard

- [x] Language, goal, and timezone onboarding
- [x] Persist preferences
- [x] Dashboard from backend aggregates
- [x] Empty, loading, and error states

## Phase 5 — Core learning engine

- [x] Lesson steps and resume
- [x] Completion validation
- [x] Idempotent rewards
- [x] Progress survives refresh

## Phase 6 — Flashcards and spaced repetition

- [ ] Due cards
- [ ] Four ratings
- [ ] Backend scheduler
- [ ] Review history
- [ ] Algorithm unit tests

## Phase 7 — Quizzes

- [ ] Five question types
- [ ] Public payloads hide answers
- [ ] Server-side grading
- [ ] Attempt history

## Phase 8 — Progress and gamification

- [ ] Daily activity
- [ ] XP ledger
- [ ] Streaks in the user's timezone
- [ ] Server-controlled achievements

## Phase 9 — Learning companion

- [ ] CSS or lightweight animation states
- [ ] Predefined messages only
- [ ] Reduced-motion support
- [ ] No AI calls

## Phase 10 — Security and quality review

- [ ] JWT, authorization, RLS, CORS, validation, rate limits
- [ ] Secrets scan
- [ ] Dependency checks
- [ ] Cross-user tests
- [ ] Frontend tests

## Phase 11 — Deployment

- [ ] Ask which Cloudflare account to use
- [ ] Ask which Render account to use
- [ ] Ask which Supabase production project to use
- [ ] Recheck free-tier terms
- [ ] Configure production CORS and env vars
- [ ] Run migrations and seed content
- [ ] Verify cold start, health, auth, and learning flows
- [ ] Document and test manual backup

## Phase 12 — Beta

- [ ] Invite 20–50 users only after the owner approves the beta process
- [ ] Measure the listed retention and completion metrics
- [ ] Do not add AI because it is available
