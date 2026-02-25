from datetime import datetime, timezone

from beanie import PydanticObjectId

from src.models import User
from src.schemas.users import CreateUserRequest, UpdateUserRequest


class UserService:
    @staticmethod
    async def list_users() -> list[User]:
        return await User.find_all().sort(-User.created_at).to_list()

    @staticmethod
    async def get_user(user_id: str) -> User | None:
        object_id = PydanticObjectId(user_id)
        return await User.find_one({"_id": object_id})

    @staticmethod
    async def create_user(data: CreateUserRequest) -> User:
        user = User(
            name=data.name,
            email=data.email,
            role=data.role,
            permissions=data.permissions or [],
        )
        await user.insert()
        return user

    @staticmethod
    async def update_user(user: User, data: UpdateUserRequest) -> User:
        base = data.model_dump(exclude_unset=True)
        for key, value in base.items():
            setattr(user, key, value)

        user.updated_at = datetime.now(timezone.utc)
        await user.save()
        return user

    @staticmethod
    async def delete_user(user: User) -> None:
        await user.delete()

    @staticmethod
    async def generate_metrics() -> dict:
        users_count = await User.find_all().count()
        return {"count": users_count}
