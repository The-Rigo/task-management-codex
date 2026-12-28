from concurrent.futures import ThreadPoolExecutor
from itertools import product
from uuid import uuid4


def test_register_race(client):
    body = dict(email=f"{uuid4()}@example.org", password="strongpass", name="Ana")
    with ThreadPoolExecutor(2) as pool:
        assert sorted(
            pool.map(
                lambda _: client.post("/auth/register", json=body).status_code, range(2)
            )
        ) == [201, 409]
    body.pop("name")
    body["password"] = "bad"
    with ThreadPoolExecutor(5) as pool:
        assert sorted(
            pool.map(
                lambda _: client.post("/auth/login", json=body).status_code, range(5)
            )
        ) == [401] * 4 + [429]
    body["password"] = "strongpass"
    assert client.post("/auth/login", json=body).status_code == 429


def test_pages(client, headers, other, test_database_url):
    import psycopg

    with psycopg.connect(test_database_url) as conn:
        assert (
            conn.execute(
                "select count(*) from flyway_schema_history where success and version is not null"
            ).fetchone()[0]
            == 4
        )
    ids = []
    for i in range(41):
        data = client.post(
            "/tasks",
            json=dict(title=str(i), priority=["low", "medium", "high"][i % 3]),
            headers=headers,
        ).json()["data"]
        ids.insert(0, data["id"])
    for page in range(1, 4):
        result = client.get("/tasks", params=dict(page=page), headers=headers).json()[
            "data"
        ]
        assert result["total"] == 41
        assert [x["id"] for x in result["items"]] == ids[(page - 1) * 20 : page * 20]
    assert client.get("/tasks", headers=other).json()["data"]["total"] == 0
    for status, priority in product(
        [None, "pending", "completed"], [None, "low", "medium", "high"]
    ):
        params = {k: v for k, v in dict(status=status, priority=priority).items() if v}
        result = client.get("/tasks", headers=headers, params=params).json()["data"]
        assert result["total"] == (
            0
            if status == "completed"
            else {None: 41, "low": 14, "medium": 14, "high": 13}[priority]
        )


def test_all_filter_combinations(client, headers):
    rows = []
    for status, priority in product(
        ["pending", "completed"], ["low", "medium", "high"]
    ):
        task = client.post(
            "/tasks", headers=headers, json={"title": priority, "priority": priority}
        ).json()["data"]
        if status == "completed":
            task = client.patch(
                "/tasks/" + task["id"], headers=headers, json={"status": status}
            ).json()["data"]
        rows.insert(0, task)
    for status, priority in product(
        [None, "pending", "completed"], [None, "low", "medium", "high"]
    ):
        filters = {
            k: v for k, v in {"status": status, "priority": priority}.items() if v
        }
        expected = [row for row in rows if all(row[k] == v for k, v in filters.items())]
        result = client.get("/tasks", headers=headers, params=filters).json()["data"]
        assert result["items"] == expected
        assert result["total"] == len(expected)
