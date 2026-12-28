import logging
import time
import uuid

from app.core.errors import Problem
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from psycopg import OperationalError
from psycopg_pool import PoolTimeout
from starlette.exceptions import HTTPException


def error(status, code, message, headers=None, **details):
    return JSONResponse(
        {"error": dict(code=code, message=message, **details)}, status, headers=headers
    )


def configure(app: FastAPI):
    @app.exception_handler(Problem)
    async def known(request, exc):
        return error(exc.status, exc.code, exc.message, exc.headers)

    @app.exception_handler(HTTPException)
    async def http(request, exc):
        return error(
            exc.status_code, "HTTP_ERROR", "Solicitud no permitida", exc.headers
        )

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        if any(e["type"] == "json_invalid" for e in exc.errors()):
            return error(400, "INVALID_JSON", "El cuerpo no contiene JSON válido")
        fields = {}
        for e in exc.errors():
            name = str(e["loc"][-1])
            fields[name] = {
                "missing": "Campo obligatorio",
                "extra_forbidden": "Campo no permitido",
                "string_too_long": f"Máximo {e.get('ctx', {}).get('max_length', '')} caracteres",
                "string_too_short": f"Mínimo {e.get('ctx', {}).get('min_length', '')} caracteres",
            }.get(e["type"], "Revisa el valor ingresado")
        return error(
            422, "VALIDATION_ERROR", "Revisa los campos indicados", fields=fields
        )

    @app.middleware("http")
    async def log(request: Request, call_next):
        start = time.monotonic()
        rid = uuid.uuid4().hex
        try:
            response = await call_next(request)
        except (OperationalError, PoolTimeout):
            response = error(
                503, "SERVICE_UNAVAILABLE", "Servicio temporalmente no disponible"
            )
        except Exception as exc:
            logging.error("request=%s exception=%s", rid, type(exc).__name__)
            response = error(500, "INTERNAL_ERROR", "Error interno del servidor")
        response.headers.update({"Cache-Control": "no-store", "X-Request-ID": rid})
        logging.getLogger("uvicorn.error").info(
            "request=%s route=%s status=%d ms=%.1f",
            rid,
            getattr(request.scope.get("route"), "path", "unknown"),
            response.status_code,
            1000 * (time.monotonic() - start),
        )
        return response
