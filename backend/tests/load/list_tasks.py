"""Run from backend. Start a private API and seed only the dedicated local test DB."""

import asyncio
import os
from datetime import datetime, timezone
from statistics import quantiles
from time import monotonic
from uuid import uuid4

import httpx
import psycopg
import uvicorn
from app.core.security import Security
from app.core.settings import ROOT, Settings
from dotenv import dotenv_values
from psycopg.conninfo import conninfo_to_dict


async def main():
    env = {**dotenv_values(ROOT / ".env"), **os.environ}
    url = env["TEST_DATABASE_URL"]
    db = conninfo_to_dict(url)
    if (
        db.get("host") not in ("127.0.0.1", "localhost")
        or db.get("dbname") != "personal_tasks_test"
        or conninfo_to_dict(env["DATABASE_URL"]).get("dbname") == db["dbname"]
        or db.keys() - {"host", "dbname", "user", "port", "password"}
    ):
        raise RuntimeError("An isolated test database is required")
    os.environ["DATABASE_URL"] = url
    sec = Security(Settings())
    ids = [uuid4() for _ in range(10)]
    server = uvicorn.Server(
        uvicorn.Config(
            "app.main:app",
            host="127.0.0.1",
            port=0,
            log_level="warning",
            access_log=False,
        )
    )
    runner = asyncio.create_task(server.serve())
    try:
        while not server.started:
            if runner.done():
                raise RuntimeError("API startup failed")
            await asyncio.sleep(0.1)
        port = server.servers[0].sockets[0].getsockname()[1]
        with psycopg.connect(url) as conn:
            for uid in ids:
                conn.execute(
                    "INSERT INTO users(id,name,email,password_hash) VALUES(%s,'Load',%s,%s)",
                    (uid, f"{uid}@example.org", sec.hash(str(uuid4()))),
                )
                conn.execute(
                    """INSERT INTO tasks(owner_id,title,priority,status)
    SELECT %s,'Task '||n,(ARRAY['low','medium','high'])[1+n%%3],
    CASE WHEN n%%2=0 THEN 'pending' ELSE 'completed' END FROM generate_series(1,1000) n""",
                    (uid,),
                )
        times = []
        errors = 0
        async with httpx.AsyncClient(
            base_url=f"http://127.0.0.1:{port}/api/v1/", trust_env=False
        ) as client:

            async def worker(uid):
                nonlocal errors
                token = sec.issue(uid, datetime.now(timezone.utc))
                i = 0
                while monotonic() < start + 360:
                    then = monotonic()
                    try:
                        result = await client.get(
                            "tasks",
                            params={
                                "page": 1 + i % 8,
                                **(
                                    [
                                        {},
                                        {"priority": "low"},
                                        {"status": "pending"},
                                        {"priority": "high", "status": "completed"},
                                    ][(i // 8) % 4]
                                ),
                            },
                            headers={"Authorization": "Bearer " + token},
                        )
                        result.raise_for_status()
                        if then >= start + 60:
                            times.append(1000 * (monotonic() - then))
                    except httpx.HTTPError:
                        if then >= start + 60:
                            errors += 1
                    i += 1
                    await asyncio.sleep(0.15)

            start = monotonic()
            await asyncio.gather(*(worker(uid) for uid in ids))
        p95 = quantiles(times, n=100)[94]
        print(f"success={len(times)} errors={errors} p95={p95:.2f}ms")
        if errors or p95 >= 500:
            raise RuntimeError("Performance target missed")
    finally:
        server.should_exit = True
        await runner
        with psycopg.connect(url) as conn:
            conn.execute("DELETE FROM tasks WHERE owner_id=ANY(%s)", (ids,))
            conn.execute("DELETE FROM users WHERE id=ANY(%s)", (ids,))


if __name__ == "__main__":
    asyncio.run(main())
