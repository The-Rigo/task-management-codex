import os
import subprocess
from pathlib import Path
from uuid import uuid4

import psycopg
import pytest
from app.main import app
from dotenv import dotenv_values
from fastapi.testclient import TestClient
from psycopg.conninfo import conninfo_to_dict

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def test_database_url():
    env = {**dotenv_values(ROOT / ".env", encoding="utf-8-sig"), **os.environ}
    url = env.get("TEST_DATABASE_URL")
    if not url or not env.get("DATABASE_URL"):
        pytest.fail("Configure DATABASE_URL and TEST_DATABASE_URL")
    test = conninfo_to_dict(url)
    dev = conninfo_to_dict(env["DATABASE_URL"])
    if (
        test.get("dbname") != "personal_tasks_test"
        or test.get("dbname") in (dev.get("dbname"), env.get("POSTGRES_DB"))
        or test.get("host") not in {"127.0.0.1", "localhost"}
        or test.get("port", "5432") != "5432"
        or test.keys() - {"dbname", "host", "port", "user", "password"}
    ):
        pytest.fail("Only the isolated local Compose database is permitted")
    with psycopg.connect(url) as conn:
        if conn.info.server_version // 10000 != 16:
            pytest.fail("PostgreSQL 16 required")
        token = conn.execute(
            "SELECT system_identifier FROM pg_control_system()"
        ).fetchone()[0]

    command = ["docker", "compose"]
    identity = subprocess.check_output(
        command
        + [
            "exec",
            "-T",
            "db",
            "psql",
            "-U",
            env["POSTGRES_USER"],
            "-d",
            "personal_tasks_test",
            "-Atc",
            "SELECT system_identifier FROM pg_control_system()",
        ],
        cwd=ROOT,
        text=True,
    )
    if identity.strip() != str(token):
        pytest.fail("TEST_DATABASE_URL must point to this Compose instance")
    for action in ("migrate", "validate", "migrate"):
        subprocess.run(
            command
            + [
                "run",
                "--rm",
                "-e",
                "FLYWAY_URL=jdbc:postgresql://db:5432/personal_tasks_test",
                "migrate",
                action,
            ],
            cwd=ROOT,
            check=True,
        )
    return url


@pytest.fixture
def client(test_database_url, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", test_database_url)
    with TestClient(app, base_url="http://testserver/api/v1/") as session:
        yield session


def sign_in(client):
    data = dict(email=f"{uuid4()}@example.org", password="password")
    r = client.post("/auth/register", json=dict(name="Ana", **data))
    assert r.status_code == 201, r.text
    result = client.post("/auth/login", json=data)
    assert result.status_code == 200, result.text
    return {"Authorization": "Bearer " + result.json()["data"]["access_token"]}


@pytest.fixture
def headers(client):
    return sign_in(client)


@pytest.fixture
def other(client):
    return sign_in(client)
