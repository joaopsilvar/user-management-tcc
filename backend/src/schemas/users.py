from pydantic import BaseModel, ConfigDict, EmailStr, Field

from src.models import UserRole


class CreateUserRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    role: UserRole = UserRole.MEMBER
    permissions: list[str] | None = None


class UpdateUserRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=2, max_length=120)
    email: EmailStr | None = None
    role: UserRole | None = None
    permissions: list[str] | None = None
