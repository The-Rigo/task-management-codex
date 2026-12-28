from contextlib import ExitStack

from app.core.security import Security
from fastapi import Depends, Request
from fastapi.security import HTTPBearer


def connection(request: Request):
    # FastAPI resolves dependencies before it validates the request body.
    # Check out a connection only when the validated handler needs it.
    with ExitStack() as stack:
        def acquire():
            conn = stack.enter_context(request.app.state.pool.connection())
            conn.autocommit = True
            return conn

        yield acquire


def security(request: Request):
    return Security(request.app.state.settings)


def identity(credentials=Depends(HTTPBearer(auto_error=False)), sec=Depends(security)):
    return sec.subject(credentials.credentials if credentials else "")
