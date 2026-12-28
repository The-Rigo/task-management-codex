from typing import Annotated
from uuid import UUID

from app.api.dependencies import connection, identity
from app.api.task_schemas import CreateTask, Filters, Page, Task, TaskPatch
from app.repositories.tasks import TaskRepository
from app.services.tasks import Tasks
from fastapi import APIRouter, Depends, Query, Response

router = APIRouter(prefix="/tasks")


def service(owner=Depends(identity), acquire=Depends(connection)):
    return lambda: Tasks(TaskRepository(acquire()), owner)


@router.post("", status_code=201, response_model=dict[str, Task])
def create(body: CreateTask, get_service=Depends(service)):
    return {"data": get_service().add(body.model_dump())}


@router.get("", response_model=dict[str, Page])
def listing(filters: Annotated[Filters, Query()], get_service=Depends(service)):
    return {"data": get_service().page(filters.model_dump())}


@router.get("/{id}", response_model=dict[str, Task])
def detail(id: UUID, get_service=Depends(service)):
    return {"data": get_service().get(id)}


@router.patch("/{id}", response_model=dict[str, Task])
def update(id: UUID, body: TaskPatch, get_service=Depends(service)):
    return {"data": get_service().update(id, body.model_dump(exclude_unset=True))}


@router.delete("/{id}", status_code=204)
def remove(id: UUID, get_service=Depends(service)):
    get_service().remove(id)
    return Response(status_code=204)
