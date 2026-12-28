from datetime import datetime, timedelta, timezone
from uuid import uuid4

from app.core.security import Security


def test_protection(client, headers, other):
    expired = Security(client.app.state.settings).issue(
        uuid4(), datetime.now(timezone.utc) - timedelta(hours=2)
    )
    for owner, outsider in ((headers, other), (other, headers)):
        row = client.post("/tasks", headers=owner, json={"title": "Privada"}).json()[
            "data"
        ]
        path = "/tasks/" + row["id"]
        for method, url, body in [
            ("GET", "/tasks", None),
            ("POST", "/tasks", {"title": "Nueva"}),
            ("GET", path, None),
            ("PATCH", path, {"title": "Cambio"}),
            ("DELETE", path, None),
        ]:
            for bearer in [
                {},
                {"Authorization": "Bearer invalid"},
                {"Authorization": "Bearer " + expired},
            ]:
                r = client.request(method, url, json=body, headers=bearer)
                assert (
                    r.status_code == 401 and r.json()["error"]["code"] == "UNAUTHORIZED"
                )
            if url == path:
                a = client.request(method, path, json=body, headers=outsider)
                b = client.request(
                    method, "/tasks/" + str(uuid4()), json=body, headers=outsider
                )
                assert a.status_code == b.status_code == 404 and a.json() == b.json()
        assert (
            client.post(
                "/tasks", json=dict(title="X", owner_id=str(uuid4())), headers=owner
            ).status_code
            == 422
        )
        assert (
            client.patch(
                path, json=dict(owner_id=str(uuid4())), headers=owner
            ).status_code
            == 422
        )
        assert client.get(path, headers=owner).json()["data"] == row
        assert client.get("/tasks", headers=owner).json()["data"]["total"] == 1
        assert client.delete(path, headers=owner).status_code == 204
