import asyncio
from datetime import datetime, timezone

from beanie import PydanticObjectId

from src.models import Task, TaskStatus
from src.schemas.tasks import CreateTaskRequest, UpdateTaskRequest


class TaskService:
    @staticmethod
    async def list_tasks() -> list[Task]:
        return await Task.find_all().sort(-Task.created_at).to_list()

    @staticmethod
    async def get_task(task_id: str) -> Task | None:
        object_id = PydanticObjectId(task_id)
        return await Task.find_one({"_id": object_id})

    @staticmethod
    async def create_task(data: CreateTaskRequest) -> Task:
        task = Task(
            title=data.title,
            description=data.description,
            status=data.status,
            assigned_user_ids=[PydanticObjectId(user_id) for user_id in data.assigned_user_ids],
            due_date=data.due_date,
        )
        await task.insert()
        return task

    @staticmethod
    async def update_task(task: Task, data: UpdateTaskRequest) -> Task:
        base = data.model_dump(exclude_unset=True)
        for key, value in base.items():
            if key == "assigned_user_ids" and value is not None:
                value = [PydanticObjectId(user_id) for user_id in value]
            setattr(task, key, value)

        task.updated_at = datetime.now(timezone.utc)
        await task.save()
        return task

    @staticmethod
    async def delete_task(task: Task) -> None:
        await task.delete()

    @staticmethod
    async def generate_metrics() -> dict:
        tasks_count, todo_count, in_progress_count, done_count = await asyncio.gather(
            Task.find_all().count(),
            Task.find(Task.status == TaskStatus.TODO).count(),
            Task.find(Task.status == TaskStatus.IN_PROGRESS).count(),
            Task.find(Task.status == TaskStatus.DONE).count(),
        )
        tasks_by_status = {
            "todo": todo_count,
            "in_progress": in_progress_count,
            "done": done_count,
        }
        return {"count": tasks_count, "by_status": tasks_by_status}
