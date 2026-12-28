from app.api.auth_schemas import Login, Register
from app.api.dependencies import connection, security
from app.repositories.auth import AuthRepository
from app.services.auth import Auth
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/auth")


def service(acquire=Depends(connection), sec=Depends(security)):
    return lambda: Auth(AuthRepository(acquire()), sec)


@router.post("/register", status_code=201)
def register(body: Register, get_service=Depends(service)):
    return {"data": get_service().register(**body.model_dump())}


@router.post("/login")
def login(body: Login, get_service=Depends(service)):
    return {"data": get_service().login(**body.model_dump())}
