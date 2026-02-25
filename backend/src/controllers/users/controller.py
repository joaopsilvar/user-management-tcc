from aws_lambda_powertools.event_handler.router import APIGatewayRouter

from src.core.responses import NoContentResponse, NotFoundResponse
from src.schemas.users import CreateUserRequest, UpdateUserRequest
from src.services import UserService
from src.utils.async_adapter import async_to_sync

router = APIGatewayRouter()


@router.get("/users")
@async_to_sync
async def list_users():
    users = await UserService.list_users()
    data = [user.dump_to_response() for user in users]
    return data

@router.get("/users/<user_id>")
@async_to_sync
async def get_user(user_id: str):
    user = await UserService.get_user(user_id)
    if not user:
        raise NotFoundResponse("User not found")

    return user.dump_to_response()

@router.post("/users")
@async_to_sync
async def create_user(payload: CreateUserRequest):
    user = await UserService.create_user(payload)
    return user.dump_to_response()


@router.put("/users/<user_id>")
@async_to_sync
async def update_user(user_id: str, payload: UpdateUserRequest):
    user = await UserService.get_user(user_id)
    if not user:
        raise NotFoundResponse("User not found")

    updated = await UserService.update_user(user, payload)
    return updated.dump_to_response()

@router.delete("/users/<user_id>")
@async_to_sync
async def delete_user(user_id: str):
    user = await UserService.get_user(user_id)
    if not user:
        return NotFoundResponse("User not found")

    await UserService.delete_user(user)
    return NoContentResponse()
