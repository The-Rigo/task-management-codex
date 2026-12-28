import re
from datetime import date, datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

Priority = Literal["low", "medium", "high"]
Status = Literal["pending", "completed"]


class CreateTask(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(None, max_length=2000)
    priority: Priority = "medium"
    due_date: date | None = None

    @field_validator("title", mode="before")
    @classmethod
    def trim(cls, v):
        return v.strip() if isinstance(v, str) else v

    @field_validator("due_date", mode="before")
    @classmethod
    def parse_date(cls, v):
        if isinstance(v, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", v):
            return date.fromisoformat(v)
        return v


class Task(CreateTask):
    id: UUID
    status: Status
    created_at: datetime


class Page(BaseModel):
    items: list[Task]
    page: int
    page_size: int = 20
    total: int


class Filters(BaseModel):
    model_config = ConfigDict(extra="forbid")
    page: int = Field(1, ge=1, le=2147483647)
    status: Status | None = None
    priority: Priority | None = None

    @field_validator("page", mode="before")
    @classmethod
    def digits(cls, v):
        if isinstance(v, str) and not re.fullmatch("[0-9]+", v):
            raise ValueError("page")
        return v


class TaskPatch(CreateTask):
    title: str | None = Field(None, min_length=1, max_length=200)
    status: Status | None = None

    @model_validator(mode="after")
    def validate_patch(self):
        if not self.model_fields_set or any(
            getattr(self, k) is None
            for k in self.model_fields_set & {"title", "status"}
        ):
            raise ValueError("Invalid patch")
        return self
