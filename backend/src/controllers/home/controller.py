import asyncio

from aws_lambda_powertools.event_handler.router import APIGatewayRouter

from src.services import TaskService, UserService
from src.utils.async_adapter import async_to_sync

router = APIGatewayRouter()


@router.get("/home")
@async_to_sync
async def home_overview():
    user_metrics, task_metrics = await asyncio.gather(
        UserService.generate_metrics(),
        TaskService.generate_metrics(),
    )

    return {
        "users": {
            "total": user_metrics["count"],           
        },
        "tasks": {
            "total": task_metrics["count"],
            "by_status": task_metrics["tasks_by_status"],
        },
    }
