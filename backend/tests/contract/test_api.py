from uuid import uuid4

from app.api.dependencies import connection
from psycopg import OperationalError


def test_contract(client, headers):
    def check(r, status, code=None):
        assert r.status_code == status, r.text
        assert r.headers["cache-control"] == "no-store"
        if code:
            assert r.json()["error"]["code"] == code and r.json()["error"]["message"]
        elif status != 204:
            assert set(r.json()) == {"data"}
            return r.json()["data"]
        else:
            assert not r.content

    email = f"{uuid4()}@example.org"
    credentials = dict(email=email, password="12345678")
    check(
        client.post(
            "/auth/register", json=dict(name="Ana", email=email, password="1234567")
        ),
        422,
        "VALIDATION_ERROR",
    )
    user = check(
        client.post("/auth/register", json=dict(name=" Ana ", **credentials)), 201
    )
    assert user["name"] == "Ana" and set(user) == {"name", "email", "id"}
    check(
        client.post(
            "/auth/register",
            json=dict(name="Ana", email=email.upper(), password="12345678"),
        ),
        409,
        "EMAIL_IN_USE",
    )
    assert (
        check(client.post("/auth/login", json=credentials), 200)["expires_in"] == 3600
    )
    for i in range(5):
        r = client.post("/auth/login", json=dict(email=email, password="wrong"))
        if i < 4:
            check(r, 401, "INVALID_CREDENTIALS")
            assert r.json()["error"]["message"] == "Correo o contraseña incorrectos"
        else:
            check(r, 429, "LOGIN_LOCKED")
            assert r.headers["retry-after"] == "900"
    check(
        client.post(
            "/tasks",
            headers={**headers, "Content-Type": "application/json"},
            content="{",
        ),
        400,
        "INVALID_JSON",
    )
    for fields in [
        dict(title=1),
        dict(title="   "),
        dict(title="a" * 201),
        dict(description="a" * 2001),
        dict(due_date="2024-02-30"),
        dict(status="completed"),
        dict(priority="bad"),
    ]:
        check(
            client.post("/tasks", headers=headers, json={"title": "A", **fields}),
            422,
            "VALIDATION_ERROR",
        )
    task = check(
        client.post(
            "/tasks",
            headers=headers,
            json=dict(title="ñ" * 200, description="b" * 2000, due_date="2000-01-01"),
        ),
        201,
    )
    assert task["priority"] == "medium" and task["status"] == "pending"
    url = "/tasks/" + task["id"]
    assert check(client.get(url, headers=headers), 200) == task
    assert check(client.get("/tasks", headers=headers), 200)["items"] == [task]
    for fields in [
        {},
        {"title": None},
        {"priority": None},
        {"status": None},
        {"extra": True},
    ]:
        check(client.patch(url, headers=headers, json=fields), 422, "VALIDATION_ERROR")
    changes = dict(description=None, due_date=None, status="completed")
    assert check(client.patch(url, headers=headers, json=changes), 200) == dict(
        task, **changes
    )
    check(client.delete(url, headers=headers), 204)
    check(
        client.patch(url, json={"title": "A"}, headers=headers), 404, "TASK_NOT_FOUND"
    )
    for exc, status, code in [
        (RuntimeError, 500, "INTERNAL_ERROR"),
        (OperationalError, 503, "SERVICE_UNAVAILABLE"),
    ]:

        def fail():
            raise exc("private")

        client.app.dependency_overrides[connection] = fail
        try:
            r = client.get("/tasks", headers=headers)
            check(r, status, code)
            assert "private" not in r.text
        finally:
            client.app.dependency_overrides.clear()
