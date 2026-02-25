from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from src.models import TaskStatus


class CreateTaskRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=3, max_length=150)
    description: str | None = Field(default=None, max_length=1000)
    status: TaskStatus = TaskStatus.TODO
    assigned_user_ids: list[str] = Field(default_factory=list)
    due_date: datetime | None = None


class UpdateTaskRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=3, max_length=150)
    description: str | None = Field(default=None, max_length=1000)
    status: TaskStatus | None = None
    assigned_user_ids: list[str] | None = None
    due_date: datetime | None = None
