from uuid import UUID

from fastapi.testclient import TestClient

from app.core.errors import AppError
from app.main import app
from app.seed.a1_library import lesson_id

USER_A = UUID("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")
LESSON_ID = lesson_id("en", "fr", 2)


def _authorize(monkeypatch) -> None:
    def fake_verify(token: str, settings=None):
        if token != "token-a":
            raise AppError(401, "UNAUTHENTICATED", "Authentication is required")
        return {"sub": str(USER_A), "aud": "authenticated"}

    monkeypatch.setattr("app.core.auth.verify_access_token", fake_verify)


def test_lesson_progress_resume_and_idempotent_completion(monkeypatch) -> None:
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

    started = client.get(f"/api/v1/lessons/{LESSON_ID}/progress", headers=headers)
    assert started.status_code == 200
    assert started.json()["data"]["status"] in {"not_started", "in_progress", "completed"}

    skipped = client.put(
        f"/api/v1/lessons/{LESSON_ID}/progress",
        headers=headers,
        json={"current_step": 3},
    )
    if started.json()["data"]["status"] != "completed":
        assert skipped.status_code == 400

    incomplete = client.post(f"/api/v1/lessons/{LESSON_ID}/complete", headers=headers)
    if started.json()["data"]["current_step"] < 4:
        assert incomplete.status_code == 409

    for step in range(0, 5):
        moved = client.put(
            f"/api/v1/lessons/{LESSON_ID}/progress",
            headers=headers,
            json={"current_step": step},
        )
        assert moved.status_code == 200
        assert moved.json()["data"]["current_step"] == step or moved.json()["data"][
            "status"
        ] == "completed"

    resumed = client.get(f"/api/v1/lessons/{LESSON_ID}/progress", headers=headers)
    assert resumed.json()["data"]["current_step"] >= 4 or resumed.json()["data"][
        "status"
    ] == "completed"

    rejected = client.post(
        f"/api/v1/lessons/{LESSON_ID}/complete",
        headers=headers,
        json={"xp": 999},
    )
    assert rejected.status_code == 400

    first = client.post(f"/api/v1/lessons/{LESSON_ID}/complete", headers=headers)
    second = client.post(f"/api/v1/lessons/{LESSON_ID}/complete", headers=headers)
    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["data"]["already_completed"] is True
    assert second.json()["data"]["xp_awarded"] == 0

    dashboard = client.get("/api/v1/dashboard", headers=headers)
    assert dashboard.status_code == 200
    assert dashboard.json()["data"]["completed_lessons"] >= 1
    assert dashboard.json()["data"]["flashcards_due"] >= 1
