from fastapi.testclient import TestClient

from app.main import app


def test_health_returns_minimal_status(monkeypatch) -> None:
    monkeypatch.setattr("app.api.health.check_database_connection", lambda: True)
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert "database" not in response.json()
    assert "DATABASE_URL" not in response.text


def test_health_degraded_when_database_unavailable(monkeypatch) -> None:
    monkeypatch.setattr("app.api.health.check_database_connection", lambda: False)
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {"status": "degraded"}


def test_cors_rejects_unknown_origin(monkeypatch) -> None:
    monkeypatch.setattr("app.api.health.check_database_connection", lambda: True)
    client = TestClient(app)

    response = client.get("/health", headers={"Origin": "https://evil.example"})

    assert "access-control-allow-origin" not in {k.lower() for k in response.headers}


def test_cors_allows_local_frontend_origin(monkeypatch) -> None:
    monkeypatch.setattr("app.api.health.check_database_connection", lambda: True)
    client = TestClient(app)

    response = client.get("/health", headers={"Origin": "http://127.0.0.1:5173"})

    assert response.headers.get("access-control-allow-origin") == "http://127.0.0.1:5173"
