# API contract

Base path: `/api/v1/`  
Health path: `/health`  
Auth header for private endpoints: `Authorization: Bearer <supabase_access_token>`

The backend uses the verified token subject as the user id. Request bodies must not include a trusted `user_id`.

## 1. Envelopes

Success:

```json
{
  "data": {},
  "message": "Success"
}
```

Error:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "The supplied data is invalid",
    "details": []
  }
}
```

Paginated list `data`:

```json
{
  "items": [],
  "page": 1,
  "page_size": 20,
  "total_items": 0,
  "total_pages": 0
}
```

Defaults: `page=1`, `page_size=20`, maximum `page_size=50`.

## 2. Error codes

| HTTP | Code | When |
|---|---|---|
| 400 | `VALIDATION_ERROR` | Invalid body, query, UUID, enum, or language pair |
| 401 | `UNAUTHENTICATED` | Missing, expired, or invalid token |
| 403 | `FORBIDDEN` | Authenticated but not allowed |
| 404 | `NOT_FOUND` | Missing or unpublished resource, or private row not owned by caller |
| 409 | `CONFLICT` | Duplicate completion race or illegal state transition |
| 429 | `RATE_LIMITED` | Local rate limit exceeded |
| 500 | `INTERNAL_ERROR` | Unexpected failure; no internals in the body |

## 3. Auth and profile

### `GET /api/v1/users/me`

Private. Creates the profile on first call if needed.

```json
{
  "data": {
    "id": "uuid",
    "display_name": null,
    "timezone": "UTC",
    "created_at": "2026-12-20T00:00:00Z"
  },
  "message": "Success"
}
```

### `PATCH /api/v1/users/me`

Proposed addition for `display_name` and `timezone`. If the owner rejects a new endpoint, these fields stay on the learning-profile update only.

### `GET /api/v1/users/me/learning-profile`

Private. `404` with `LEARNING_PROFILE_REQUIRED` if onboarding is incomplete.

### `PUT /api/v1/users/me/learning-profile`

Private. Upsert.

```json
{
  "explanation_language_code": "en",
  "target_language_code": "fr",
  "level": "A1",
  "daily_goal_minutes": 5,
  "timezone": "Asia/Kolkata"
}
```

Rules:

- language codes must exist and be active
- explanation and target must differ
- `daily_goal_minutes` is 5 or 10
- `level` is `A1` in Phase 1
- timezone must be a valid IANA name
- profile timezone and learning profile update in one transaction

## 4. Languages

### `GET /api/v1/languages`

Public. Active languages only.

### `GET /api/v1/languages/pairs`

Public. The six Phase 1 directions, each with a published-course count.

## 5. Dashboard

### `GET /api/v1/dashboard`

Private. All numbers come from database records for the current user.

```json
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
    "weekly_activity": [
      {
        "activity_date": "2026-12-20",
        "minutes_spent": 2,
        "lessons_completed": 0,
        "xp_earned": 0
      }
    ]
  },
  "message": "Success"
}
```

If onboarding is incomplete, return `409` `LEARNING_PROFILE_REQUIRED`.

## 6. Courses and lessons

Catalog reads require authentication under the Phase 0 proposal.

### `GET /api/v1/courses`

Query: `target_language`, `explanation_language`, `level`, `page`, `page_size`.

Returns published courses only. If the query omits languages, use the caller's learning profile.

### `GET /api/v1/courses/{course_id}`

Published course plus published lesson summaries. Unpublished courses return 404.

### `GET /api/v1/lessons/{lesson_id}`

Published lesson content only. The payload includes validated `content` and ordered vocabulary summaries. It does not include quiz answer keys.

### `GET /api/v1/lessons/{lesson_id}/progress`

If no row exists, return `not_started` with `current_step = 0` rather than fabricating completion.

### `PUT /api/v1/lessons/{lesson_id}/progress`

```json
{ "current_step": 2 }
```

The backend rejects steps outside the lesson schema and rejects moving backward past completed work only if that rule is later approved. Default proposal: allow resume, allow forward movement by one step at a time, reject skipping ahead.

### `POST /api/v1/lessons/{lesson_id}/complete`

No client score or XP fields.

Server transaction:

1. Confirm published lesson access.
2. Confirm required steps are complete.
3. Mark progress completed if not already completed.
4. Insert reward event `lesson_complete:{user_id}:{lesson_id}` if absent.
5. Create missing flashcard states.
6. Update daily activity.
7. Evaluate achievements.

A repeated call returns the existing completion and does not award XP again.

## 7. Vocabulary

### `GET /api/v1/vocabulary`

Query: `language_code`, `explanation_language_code`, `search`, `page`, `page_size`.

### `GET /api/v1/vocabulary/{vocabulary_id}`

Requires `explanation_language_code` or uses the caller's learning profile. Returns word, translation, pronunciation, phonetic text, optional audio URL, and examples.

## 8. Flashcards

### `GET /api/v1/flashcards/due?limit=20`

Returns due cards for the current user only. `limit` maximum 50.

### `POST /api/v1/flashcards/{vocabulary_id}/review`

```json
{ "rating": "difficult" }
```

Allowed ratings: `easy`, `got_it`, `difficult`, `forgot`.

Rejected if the body contains `next_review_at`, `interval_days`, `ease_factor`, or `repetitions`.

The server updates state, appends history, updates activity, and returns the new due time.

## 9. Quizzes

### `GET /api/v1/lessons/{lesson_id}/quiz`

Returns active questions and public options. Omits correct answers and, until submit, explanations.

Public `question_data` examples:

```json
{ "type": "multiple_choice" }
{ "type": "matching", "left": [{ "id": "l1", "text": "bonjour" }], "right": [{ "id": "r1", "text": "hello" }] }
{ "type": "fill_blank", "sentence": "Je ___ Marie." }
{ "type": "word_order", "tokens": [{ "id": "t1", "text": "Je" }, { "id": "t2", "text": "suis" }] }
{ "type": "translation", "source_text": "Good morning" }
```

Matching and word-order IDs are shuffled and do not encode the answer.

### `POST /api/v1/lessons/{lesson_id}/quiz/submit`

```json
{
  "answers": [
    { "question_id": "uuid", "answer": "uuid-or-validated-value" }
  ]
}
```

Answer shapes:

| Type | `answer` |
|---|---|
| `multiple_choice` | option UUID |
| `matching` | array of `{ "left_id", "right_id" }` |
| `fill_blank` | string, max 150 chars |
| `word_order` | array of token UUIDs |
| `translation` | string, max 250 chars |

The server grades, stores the attempt, and returns:

```json
{
  "data": {
    "attempt_id": "uuid",
    "score": 80,
    "correct_answers": 4,
    "total_questions": 5,
    "results": [
      {
        "question_id": "uuid",
        "correct": true,
        "explanation": "..."
      }
    ]
  },
  "message": "Success"
}
```

The client cannot submit `score` or `correct_answers`. A first passing attempt may award XP once.

## 10. Progress and achievements

### `GET /api/v1/progress/summary`

Totals for lessons, words, XP, and current goal.

### `GET /api/v1/progress/weekly`

Last 7 local dates, including zero days.

### `GET /api/v1/progress/streak`

`current_streak`, `longest_streak`, `timezone`.

### `GET /api/v1/progress/vocabulary`

Learned and due counts, plus paginated learned words.

### `GET /api/v1/achievements`

Active definitions plus the current user's unlock timestamps. No unlock POST endpoint.

## 11. Health

### `GET /health`

```json
{ "status": "ok" }
```

No environment names, versions of secrets, or database URLs.

## 12. Proposed endpoints not in the original list

These are recommended, not silently added to implementation:

| Endpoint | Reason |
|---|---|
| `PATCH /api/v1/users/me` | Display name and timezone without overloading learning preferences |
| `DELETE /api/v1/users/me` | Account deletion required by schema rules |

Until approved, Phase 1 can ship without them. Learning-profile update already carries timezone.

## 13. Compatibility rules

- Do not change envelope shape without owner approval.
- Do not add client-writable reward fields.
- New response fields may be added additively after approval.
- Unpublished content is indistinguishable from missing content.
