from unittest.mock import MagicMock, Mock
from uuid import uuid4

from app.api.dependencies import identity, security
from app.main import app
from fastapi.testclient import TestClient
from psycopg_pool import PoolTimeout


def test_validation_before_database_access(monkeypatch):
    pool = Mock()
    pool.connection.side_effect = PoolTimeout("private")
    monkeypatch.setattr(app.state, "pool", pool, raising=False)
    monkeypatch.setitem(app.dependency_overrides, security, lambda: Mock())
    monkeypatch.setitem(app.dependency_overrides, identity, uuid4)
    client = TestClient(app, base_url="http://testserver/api/v1/")
    for response in (
        client.post("/auth/login", json={}),
        client.post("/auth/register", json={}),
        client.get("/tasks?page=0"),
        client.post("/tasks", json={"title": " "}),
        client.get("/tasks/invalid"),
        client.patch(f"/tasks/{uuid4()}", json={}),
        client.delete("/tasks/invalid"),
    ):
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    pool.connection.assert_not_called()
    for response in (
        client.post("/auth/login", json={"email": "ana@example.org", "password": "x"}),
        client.get("/tasks"),
    ):
        assert response.status_code == 503
        assert response.json()["error"]["code"] == "SERVICE_UNAVAILABLE"
        assert "private" not in response.text

    checkout = MagicMock()
    pool.connection.side_effect = None
    pool.connection.return_value = checkout
    conn = checkout.__enter__.return_value
    task_id = uuid4()
    conn.execute.return_value.fetchone.return_value = {"id": task_id}
    assert client.delete(f"/tasks/{task_id}").status_code == 204
    assert conn.autocommit is True
    checkout.__exit__.assert_called_once()
