from uuid import UUID

from fastapi.testclient import TestClient

from app.core.errors import AppError
from app.main import app

USER_A = UUID("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")
USER_B = UUID("bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb")


def _authorize(monkeypatch, token_to_user: dict[str, UUID]) -> None:
    def fake_verify(token: str, settings=None):
        user_id = token_to_user.get(token)
        if user_id is None:
            raise AppError(401, "UNAUTHENTICATED", "Authentication is required")
        return {"sub": str(user_id), "aud": "authenticated"}

    monkeypatch.setattr("app.core.auth.verify_access_token", fake_verify)


def test_private_profile_rejects_missing_token() -> None:
    client = TestClient(app)
    response = client.get("/api/v1/users/me")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHENTICATED"


def test_invalid_token_is_rejected(monkeypatch) -> None:
    _authorize(monkeypatch, {})
    client = TestClient(app)
    response = client.get("/api/v1/users/me", headers={"Authorization": "Bearer bad-token"})
    assert response.status_code == 401


def test_users_cannot_read_or_modify_each_other(monkeypatch) -> None:
    _authorize(monkeypatch, {"token-a": USER_A, "token-b": USER_B})
    client = TestClient(app)
    headers_a = {"Authorization": "Bearer token-a"}
    headers_b = {"Authorization": "Bearer token-b"}

    created = client.get("/api/v1/users/me", headers=headers_a)
    assert created.status_code == 200
    assert created.json()["data"]["id"] == str(USER_A)

    updated = client.patch(
        "/api/v1/users/me",
        headers=headers_a,
        json={"display_name": "Learner A", "timezone": "Asia/Kolkata"},
    )
    assert updated.status_code == 200
    assert updated.json()["data"]["display_name"] == "Learner A"

    other = client.get("/api/v1/users/me", headers=headers_b)
    assert other.status_code == 200
    assert other.json()["data"]["id"] == str(USER_B)
    assert other.json()["data"]["display_name"] is None

    preferences = client.put(
        "/api/v1/users/me/learning-profile",
        headers=headers_a,
        json={
            "explanation_language_code": "en",
            "target_language_code": "fr",
            "level": "A1",
            "daily_goal_minutes": 5,
            "timezone": "Asia/Kolkata",
        },
    )
    assert preferences.status_code == 200

    other_preferences = client.get("/api/v1/users/me/learning-profile", headers=headers_b)
    if other_preferences.status_code == 200:
        other_data = other_preferences.json()["data"]
        owner_data = preferences.json()["data"]
        assert other_data != owner_data
    else:
        assert other_preferences.status_code == 404

    changed_by_other = client.put(
        "/api/v1/users/me/learning-profile",
        headers=headers_b,
        json={
            "explanation_language_code": "de",
            "target_language_code": "en",
            "level": "A1",
            "daily_goal_minutes": 10,
            "timezone": "UTC",
        },
    )
    assert changed_by_other.status_code == 200

    still_a = client.get("/api/v1/users/me/learning-profile", headers=headers_a)
    assert still_a.json()["data"]["target_language_code"] == "fr"
    assert still_a.json()["data"]["daily_goal_minutes"] == 5
