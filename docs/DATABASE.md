# Database design

PostgreSQL on Supabase. UUID primary keys. `TIMESTAMPTZ` in UTC. `DATE` for user-local activity.

This document includes the tables required by `PROJECT_RULES.md` and two supporting tables proposed in Phase 0. Those additions need owner approval before Phase 1 migrations.

## 1. ER diagram

```mermaid
erDiagram
  AUTH_USERS ||--|| PROFILES : "id"
  PROFILES ||--o| LEARNING_PROFILES : "user_id"
  LANGUAGES ||--o{ LEARNING_PROFILES : "explanation_language_id"
  LANGUAGES ||--o{ LEARNING_PROFILES : "target_language_id"
  LANGUAGES ||--o{ COURSES : "explanation_language_id"
  LANGUAGES ||--o{ COURSES : "target_language_id"
  COURSES ||--o{ LESSONS : "course_id"
  LANGUAGES ||--o{ VOCABULARY : "language_id"
  VOCABULARY ||--o{ VOCABULARY_TRANSLATIONS : "vocabulary_id"
  LANGUAGES ||--o{ VOCABULARY_TRANSLATIONS : "explanation_language_id"
  LESSONS ||--o{ LESSON_VOCABULARY : "lesson_id"
  VOCABULARY ||--o{ LESSON_VOCABULARY : "vocabulary_id"
  PROFILES ||--o{ USER_LESSON_PROGRESS : "user_id"
  LESSONS ||--o{ USER_LESSON_PROGRESS : "lesson_id"
  PROFILES ||--o{ FLASHCARD_REVIEW_STATES : "user_id"
  VOCABULARY ||--o{ FLASHCARD_REVIEW_STATES : "vocabulary_id"
  PROFILES ||--o{ FLASHCARD_REVIEW_HISTORY : "user_id"
  VOCABULARY ||--o{ FLASHCARD_REVIEW_HISTORY : "vocabulary_id"
  LESSONS ||--o{ QUIZ_QUESTIONS : "lesson_id"
  QUIZ_QUESTIONS ||--o{ QUIZ_OPTIONS : "question_id"
  QUIZ_QUESTIONS ||--|| QUIZ_ANSWER_KEYS : "question_id"
  PROFILES ||--o{ QUIZ_ATTEMPTS : "user_id"
  LESSONS ||--o{ QUIZ_ATTEMPTS : "lesson_id"
  PROFILES ||--o{ DAILY_ACTIVITY : "user_id"
  PROFILES ||--o{ REWARD_EVENTS : "user_id"
  ACHIEVEMENTS ||--o{ USER_ACHIEVEMENTS : "achievement_id"
  PROFILES ||--o{ USER_ACHIEVEMENTS : "user_id"

  AUTH_USERS {
    uuid id PK
  }

  PROFILES {
    uuid id PK
    varchar display_name
    varchar timezone
    timestamptz created_at
    timestamptz updated_at
  }

  LANGUAGES {
    uuid id PK
    varchar code UK
    varchar name
    varchar native_name
    boolean is_active
    timestamptz created_at
  }

  LEARNING_PROFILES {
    uuid id PK
    uuid user_id UK
    uuid explanation_language_id FK
    uuid target_language_id FK
    varchar level
    smallint daily_goal_minutes
    boolean is_active
  }

  COURSES {
    uuid id PK
    varchar title
    uuid explanation_language_id FK
    uuid target_language_id FK
    varchar level
    int sequence_number
    boolean is_published
  }

  LESSONS {
    uuid id PK
    uuid course_id FK
    varchar title
    jsonb content
    smallint estimated_minutes
    int sequence_number
    boolean is_published
  }

  VOCABULARY {
    uuid id PK
    uuid language_id FK
    varchar word
    varchar pronunciation
    varchar phonetic_text
    varchar part_of_speech
    text audio_url
  }

  VOCABULARY_TRANSLATIONS {
    uuid id PK
    uuid vocabulary_id FK
    uuid explanation_language_id FK
    varchar translation
    text example_sentence
    text example_translation
  }

  LESSON_VOCABULARY {
    uuid lesson_id PK
    uuid vocabulary_id PK
    int sequence_number
  }

  USER_LESSON_PROGRESS {
    uuid id PK
    uuid user_id FK
    uuid lesson_id FK
    varchar status
    int current_step
    timestamptz completed_at
  }

  FLASHCARD_REVIEW_STATES {
    uuid id PK
    uuid user_id FK
    uuid vocabulary_id FK
    int repetitions
    int interval_days
    numeric ease_factor
    timestamptz next_review_at
  }

  FLASHCARD_REVIEW_HISTORY {
    uuid id PK
    uuid user_id FK
    uuid vocabulary_id FK
    varchar rating
    timestamptz reviewed_at
    int previous_interval_days
    int next_interval_days
  }

  QUIZ_QUESTIONS {
    uuid id PK
    uuid lesson_id FK
    varchar question_type
    text question_text
    jsonb question_data
    text explanation
    int sequence_number
    boolean is_active
  }

  QUIZ_OPTIONS {
    uuid id PK
    uuid question_id FK
    text option_text
    int sequence_number
  }

  QUIZ_ANSWER_KEYS {
    uuid question_id PK
    jsonb correct_answer
  }

  QUIZ_ATTEMPTS {
    uuid id PK
    uuid user_id FK
    uuid lesson_id FK
    numeric score
    int total_questions
    int correct_answers
    jsonb answers
    timestamptz attempted_at
  }

  DAILY_ACTIVITY {
    uuid id PK
    uuid user_id FK
    date activity_date
    int minutes_spent
    int lessons_completed
    int words_reviewed
    int xp_earned
  }

  REWARD_EVENTS {
    uuid id PK
    uuid user_id FK
    varchar event_type
    varchar idempotency_key UK
    int xp_amount
    timestamptz created_at
  }

  ACHIEVEMENTS {
    uuid id PK
    varchar code UK
    varchar name
    text description
    int xp_reward
    boolean is_active
  }

  USER_ACHIEVEMENTS {
    uuid id PK
    uuid user_id FK
    uuid achievement_id FK
    timestamptz unlocked_at
  }
```

`AUTH_USERS` is Supabase `auth.users`. Application tables do not store credentials.

## 2. Relationship notes

- One profile per auth user. `profiles.id` equals `auth.users.id`.
- One learning profile per user in Phase 1.
- A course belongs to one explanation language, one target language, and one level.
- Lessons belong to one course. User progress is stored outside lesson JSON.
- Vocabulary belongs to the target language. Translations belong to an explanation language.
- Flashcard state is current; history is append-only.
- Quiz options are public. Answer keys are private.
- Daily activity is unique per user and local date.
- Reward events make XP awards idempotent.

## 3. Required constraints

### languages

- `UNIQUE (code)`
- Seed `en`, `fr`, `de`

### learning_profiles

- `UNIQUE (user_id)`
- `CHECK (explanation_language_id <> target_language_id)`
- `CHECK (daily_goal_minutes IN (5, 10))`
- `CHECK (level IN ('A1'))` for Phase 1 writes; column remains `VARCHAR(10)` for later levels

### courses

- `UNIQUE (explanation_language_id, target_language_id, level, sequence_number)`
- `CHECK (explanation_language_id <> target_language_id)`
- `CHECK (sequence_number > 0)`

### lessons

- `UNIQUE (course_id, sequence_number)`
- `CHECK (estimated_minutes BETWEEN 1 AND 30)`
- `CHECK (sequence_number > 0)`

### vocabulary

- `UNIQUE (language_id, word, part_of_speech)`
- Application normalizes `word` before insert. Case-insensitive uniqueness can be added with a unique index on `(language_id, lower(word), coalesce(part_of_speech, ''))` if the owner wants stricter protection.

### vocabulary_translations

- `UNIQUE (vocabulary_id, explanation_language_id)`

### lesson_vocabulary

- `PRIMARY KEY (lesson_id, vocabulary_id)`
- `UNIQUE (lesson_id, sequence_number)`

### user_lesson_progress

- `UNIQUE (user_id, lesson_id)`
- `CHECK (status IN ('not_started', 'in_progress', 'completed'))`
- `CHECK (current_step >= 0)`

### flashcard_review_states

- `UNIQUE (user_id, vocabulary_id)`
- `CHECK (repetitions >= 0)`
- `CHECK (interval_days >= 0)`
- `CHECK (ease_factor >= 1.30)`

### flashcard_review_history

- `CHECK (rating IN ('easy', 'got_it', 'difficult', 'forgot'))`
- No user-facing update or delete path

### quiz_questions

- `UNIQUE (lesson_id, sequence_number)`
- `CHECK (question_type IN ('multiple_choice', 'matching', 'fill_blank', 'word_order', 'translation'))`

### quiz_options

- `UNIQUE (question_id, sequence_number)`

### quiz_attempts

- `CHECK (score BETWEEN 0 AND 100)`
- `CHECK (total_questions > 0)`
- `CHECK (correct_answers >= 0 AND correct_answers <= total_questions)`

### daily_activity

- `UNIQUE (user_id, activity_date)`
- `CHECK (minutes_spent >= 0)`
- `CHECK (lessons_completed >= 0)`
- `CHECK (words_reviewed >= 0)`
- `CHECK (xp_earned >= 0)`

### achievements / user_achievements

- `UNIQUE (code)`
- `UNIQUE (user_id, achievement_id)`

### reward_events (proposed)

- `UNIQUE (idempotency_key)`
- `CHECK (xp_amount >= 0)`
- Append-only from application writes

### quiz_answer_keys (proposed)

| Column | Type | Rules |
|---|---|---|
| question_id | UUID | PK, FK quiz_questions.id |
| correct_answer | JSONB | Required, private |
| created_at | TIMESTAMPTZ | Required |
| updated_at | TIMESTAMPTZ | Required |

Example private payloads:

```json
{ "type": "multiple_choice", "option_id": "..." }
{ "type": "matching", "pairs": [{ "left_id": "...", "right_id": "..." }] }
{ "type": "fill_blank", "accepted": ["bonjour"] }
{ "type": "word_order", "token_ids": ["...", "..."] }
{ "type": "translation", "accepted": ["hello", "hi"] }
```

## 4. Indexes

Add btree indexes on every foreign key and on:

- `courses (explanation_language_id, target_language_id, level, is_published)`
- `lessons (course_id, is_published, sequence_number)`
- `user_lesson_progress (user_id, status)`
- `flashcard_review_states (user_id, next_review_at)`
- `flashcard_review_history (user_id, reviewed_at)`
- `quiz_questions (lesson_id, is_active, sequence_number)`
- `quiz_attempts (user_id, lesson_id, attempted_at)`
- `daily_activity (user_id, activity_date)`
- `reward_events (user_id, created_at)`
- `vocabulary (language_id, word)`

## 5. Deletion behavior

Catalog content is shared. User deletion must not remove courses, lessons, vocabulary, or achievements.

Proposed user-owned delete order, without cascading from catalog tables:

1. `reward_events`
2. `user_achievements`
3. `daily_activity`
4. `quiz_attempts`
5. `flashcard_review_history`
6. `flashcard_review_states`
7. `user_lesson_progress`
8. `learning_profiles`
9. `profiles`
10. Supabase Auth user, using a server-only admin credential

Foreign keys from user-owned rows to `profiles` should use `ON DELETE RESTRICT` unless a dedicated deletion service deletes children first. Catalog FKs also use `RESTRICT`.

## 6. Lesson content schema

`lessons.content` must validate before insert:

- `schema_version`: integer, currently `1`
- `steps`: non-empty array
- each step has `id` and `type`
- `type` is one of `intro`, `vocabulary`, `grammar`, `practice`, `summary`
- vocabulary steps reference `vocabulary_ids` that also exist in `lesson_vocabulary`
- no user ids, scores, or progress fields

## 7. Seed data

Phase 1 seeds:

- languages: English, French, German
- achievements listed in `docs/PHASE0_DECISIONS.md`
- a small reviewed A1 library after the owner approves content size

Language pairs are derived from active languages plus published courses. A separate pairs table is not required.

## 8. Row Level Security sketch

Enable RLS on all application tables.

Private tables: `profiles`, `learning_profiles`, `user_lesson_progress`, `flashcard_review_states`, `flashcard_review_history`, `quiz_attempts`, `daily_activity`, `reward_events`, `user_achievements`.

Policy pattern: `auth.uid() = user_id` or `auth.uid() = id` for `profiles`. No anonymous read. No unrestricted write.

Catalog tables: public read only for published/active rows if PostgREST remains reachable. Prefer denying anon/authenticated table access entirely if the frontend never queries Postgres.

`quiz_answer_keys` has no public policy.

FastAPI authorization remains mandatory because a privileged database role can bypass RLS.

## 9. Migration policy

- Every schema change is an Alembic revision.
- Production data is never used as a test fixture.
- Phase 1 initial migration creates the approved tables, constraints, indexes, and RLS policies.
