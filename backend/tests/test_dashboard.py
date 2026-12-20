from datetime import date
from uuid import UUID

from fastapi.testclient import TestClient

from app.core.errors import AppError
from app.main import app
from app.services.streaks import current_streak, longest_streak, qualifying_dates

USER_A = UUID("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")
USER_B = UUID("bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb")
USER_C = UUID("cccccccc-cccc-4ccc-8ccc-cccccccccccc")


def _authorize(monkeypatch, token_to_user: dict[str, UUID]) -> None:
    def fake_verify(token: str, settings=None):
        user_id = token_to_user.get(token)
        if user_id is None:
            raise AppError(401, "UNAUTHENTICATED", "Authentication is required")
        return {"sub": str(user_id), "aud": "authenticated"}

    monkeypatch.setattr("app.core.auth.verify_access_token", fake_verify)


def test_streak_helpers() -> None:
    activity = {
        date(2026, 12, 18): (5, 0),
        date(2026, 12, 19): (0, 1),
        date(2026, 12, 20): (2, 0),
    }
    qualified = qualifying_dates(activity, 5)
    assert qualified == {date(2026, 12, 18), date(2026, 12, 19)}
    assert current_streak(qualified, date(2026, 12, 20)) == 2
    assert longest_streak(qualified) == 2


def test_dashboard_requires_onboarding_and_hides_other_users(monkeypatch) -> None:
    _authorize(
        monkeypatch,
        {"token-a": USER_A, "token-b": USER_B, "token-c": USER_C},
    )
    client = TestClient(app)

    incomplete = client.get(
        "/api/v1/dashboard",
        headers={"Authorization": "Bearer token-c"},
    )
    assert incomplete.status_code == 409
    assert incomplete.json()["error"]["code"] == "LEARNING_PROFILE_REQUIRED"

    client.put(
        "/api/v1/users/me/learning-profile",
        headers={"Authorization": "Bearer token-a"},
        json={
            "explanation_language_code": "en",
            "target_language_code": "fr",
            "level": "A1",
            "daily_goal_minutes": 5,
            "timezone": "Asia/Kolkata",
        },
    )
    dashboard_a = client.get(
        "/api/v1/dashboard",
        headers={"Authorization": "Bearer token-a"},
    )
    dashboard_b = client.get(
        "/api/v1/dashboard",
        headers={"Authorization": "Bearer token-b"},
    )
    assert dashboard_a.status_code == 200
    assert dashboard_a.json()["data"]["daily_goal_minutes"] == 5
    assert dashboard_a.json()["data"]["minutes_today"] == 0
    assert dashboard_a.json()["data"]["flashcards_due"] == 0
    assert len(dashboard_a.json()["data"]["weekly_activity"]) == 7
    assert dashboard_b.status_code == 200
    assert dashboard_b.json()["data"]["daily_goal_minutes"] != dashboard_a.json()["data"][
        "daily_goal_minutes"
    ] or dashboard_b.json()["data"]["greeting_name"] != dashboard_a.json()["data"]["greeting_name"]
