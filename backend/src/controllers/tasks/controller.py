from aws_lambda_powertools.event_handler.router import APIGatewayRouter

from src.core.responses import NoContentResponse, NotFoundResponse
from src.schemas.tasks import CreateTaskRequest, UpdateTaskRequest
from src.services import TaskService
from src.utils.async_adapter import async_to_sync

router = APIGatewayRouter()


@router.get("/tasks")
@async_to_sync
async def list_tasks():
    tasks = await TaskService.list_tasks()
    data = [task.dump_to_response() for task in tasks]
    return data


@router.get("/tasks/<task_id>")
@async_to_sync
async def get_task(task_id: str):
    task = await TaskService.get_task(task_id)
    if not task:
        raise NotFoundResponse("Task not found")
    return task.dump_to_response()


@router.post("/tasks")
@async_to_sync
async def create_task(payload: CreateTaskRequest):
    task = await TaskService.create_task(payload)
    return task.dump_to_response()


@router.put("/tasks/<task_id>")
@async_to_sync
async def update_task(task_id: str, payload: UpdateTaskRequest):
    task = await TaskService.get_task(task_id)
    if not task:
        raise NotFoundResponse("Task not found")
    updated = await TaskService.update_task(task, payload)
    return updated.dump_to_response()


@router.delete("/tasks/<task_id>")
@async_to_sync
async def delete_task(task_id: str):
    task = await TaskService.get_task(task_id)
    if not task:
        return NotFoundResponse("Task not found")
    await TaskService.delete_task(task)
    return NoContentResponse()
