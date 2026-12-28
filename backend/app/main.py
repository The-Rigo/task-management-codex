from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.errors import configure
from app.api.tasks import router as task_router
from app.repositories.database import lifespan

app = FastAPI(lifespan=lifespan, title="Personal Tasks")
configure(app)
PREFIX = "/api/v1"

app.include_router(auth_router, prefix=PREFIX)

app.include_router(task_router, prefix=PREFIX)
