from contextlib import nullcontext
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from app.core.errors import Problem
from app.core.security import Security
from app.core.settings import Settings
from app.services.auth import Auth


class Fake:
    def transaction(self):
        return nullcontext()

    def lock(self, key):
        return self.state

    def save(self, key, n, end):
        self.state = dict(failures=n, locked_until=end)

    def find(self, email):
        return self.user

    def insert(self, *args):
        return None


def test_login():
    now = datetime.now(timezone.utc)
    repo = Fake()
    repo.save("", 0, None)
    sec = Security(Settings())
    auth = Auth(repo, sec, lambda: now)
    repo.user = None
    with pytest.raises(Problem) as duplicate:
        auth.register("Ana", "a@example.org", "password")
    assert duplicate.value.status == 409
    for i in range(5):
        with pytest.raises(Problem) as err:
            auth.login("a@example.org", "bad")
        assert err.value.status == (401 if i < 4 else 429)
        if i == 0:
            msg = err.value.message
            repo.user = dict(id=uuid4(), password_hash=sec.hash("password"))
        if i == 1:
            assert err.value.message == msg
    now += timedelta(minutes=14)
    with pytest.raises(Problem) as err:
        auth.login("a@example.org", "password")
    assert err.value.headers["Retry-After"] == "60"
    now += timedelta(minutes=1)
    assert auth.login("a@example.org", "password")["expires_in"] == 3600
    assert repo.state["failures"] == 0
    with pytest.raises(Problem):
        sec.subject(sec.issue(repo.user["id"], now - timedelta(hours=2)))
