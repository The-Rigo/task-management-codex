def test_two_editors(client, headers):
    task = client.post("/tasks", json=dict(title="A"), headers=headers).json()["data"]
    url = "/tasks/" + task["id"]
    first = client.get(url, headers=headers).json()["data"]
    second = client.get(url, headers=headers).json()["data"]
    assert first == second
    for body in [{"title": "B"}, {"description": "Notas"}, {"title": "C"}]:
        response = client.patch(url, headers=headers, json=body)
        assert response.status_code == 200
    assert client.get(url, headers=headers).json()["data"] == dict(
        task, title="C", description="Notas"
    )


def test_overlapping_transactions(client, headers, test_database_url):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event

    from app.core.security import Security
    from app.repositories.tasks import TaskRepository
    from psycopg import connect
    from psycopg.rows import dict_row

    owner = Security(client.app.state.settings).subject(
        headers["Authorization"].split()[1]
    )
    task = client.post("/tasks", json={"title": "First"}, headers=headers).json()[
        "data"
    ]
    ready = Event()
    with (
        connect(test_database_url, row_factory=dict_row) as a,
        connect(test_database_url, row_factory=dict_row) as b,
        ThreadPoolExecutor(1) as workers,
    ):

        def writer():
            repo = TaskRepository(b)
            assert repo.get(owner, task["id"])["title"] == "First"
            ready.set()
            repo.update(owner, task["id"], {"title": "Last"})
            b.commit()

        TaskRepository(a).update(
            owner, task["id"], {"title": "Middle", "description": "Keep"}
        )
        future = workers.submit(writer)
        ok = ready.wait(5)
        a.commit()
        future.result(timeout=10)
        assert ok
        assert TaskRepository(a).get(owner, task["id"]) == dict(
            TaskRepository(b).get(owner, task["id"]), title="Last", description="Keep"
        )
