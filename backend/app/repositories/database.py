from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.core.settings import Settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = Settings()
    app.state.settings = settings
    pool = ConnectionPool(
        str(settings.database_url),
        min_size=1,
        max_size=10,
        open=False,
        timeout=5,
        kwargs={"row_factory": dict_row, "connect_timeout": 5},
    )
    with pool:
        app.state.pool = pool
        yield
