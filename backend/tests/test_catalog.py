from uuid import UUID

from fastapi.testclient import TestClient

from app.core.errors import AppError
from app.main import app
from app.seed.a1_library import (
    HIDDEN_LESSON_ID,
    UNPUBLISHED_COURSE_ID,
    UNPUBLISHED_LESSON_ID,
    course_id,
    lesson_id,
)

USER_A = UUID("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")


def _authorize(monkeypatch) -> None:
    def fake_verify(token: str, settings=None):
        if token != "token-a":
            raise AppError(401, "UNAUTHENTICATED", "Authentication is required")
        return {"sub": str(USER_A), "aud": "authenticated"}

    monkeypatch.setattr("app.core.auth.verify_access_token", fake_verify)


def test_languages_are_public() -> None:
    client = TestClient(app)
    languages = client.get("/api/v1/languages")
    pairs = client.get("/api/v1/languages/pairs")
    assert languages.status_code == 200
    assert {item["code"] for item in languages.json()["data"]} == {"en", "fr", "de"}
    assert pairs.status_code == 200
    assert len(pairs.json()["data"]) == 6
    assert all(item["published_course_count"] == 1 for item in pairs.json()["data"])


def test_courses_require_authentication() -> None:
    client = TestClient(app)
    response = client.get("/api/v1/courses")
    assert response.status_code == 401


def test_published_catalog_and_hidden_drafts(monkeypatch) -> None:
    _authorize(monkeypatch)
    client = TestClient(app)
    headers = {"Authorization": "Bearer token-a"}

    client.put(
        "/api/v1/users/me/learning-profile",
        headers=headers,
        json={
            "explanation_language_code": "en",
            "target_language_code": "fr",
            "level": "A1",
            "daily_goal_minutes": 5,
            "timezone": "Asia/Kolkata",
        },
    )

    courses = client.get("/api/v1/courses", headers=headers)
    assert courses.status_code == 200
    items = courses.json()["data"]["items"]
    assert len(items) == 1
    assert items[0]["id"] == str(course_id("en", "fr"))
    assert items[0]["lesson_count"] == 6

    published_course = client.get(f"/api/v1/courses/{course_id('en', 'fr')}", headers=headers)
    assert published_course.status_code == 200
    lessons = published_course.json()["data"]["lessons"]
    assert len(lessons) == 6
    assert all(lesson["title"] != "Hidden draft lesson" for lesson in lessons)

    unpublished_course = client.get(f"/api/v1/courses/{UNPUBLISHED_COURSE_ID}", headers=headers)
    hidden_lesson = client.get(f"/api/v1/lessons/{HIDDEN_LESSON_ID}", headers=headers)
    unpublished_lesson = client.get(f"/api/v1/lessons/{UNPUBLISHED_LESSON_ID}", headers=headers)
    assert unpublished_course.status_code == 404
    assert hidden_lesson.status_code == 404
    assert unpublished_lesson.status_code == 404

    lesson = client.get(f"/api/v1/lessons/{lesson_id('en', 'fr', 1)}", headers=headers)
    assert lesson.status_code == 200
    payload = lesson.json()["data"]
    assert payload["content"]["schema_version"] == 1
    assert payload["vocabulary"]
    assert payload["vocabulary"][0]["word"] == "bonjour"
    assert payload["vocabulary"][0]["translation"] == "hello"
