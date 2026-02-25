from datetime import datetime, timezone
from enum import Enum

from beanie import Document
from pydantic import Field
from pymongo import IndexModel


class UserRole(str, Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    MEMBER = "member"


ROLE_PERMISSIONS = {
    UserRole.ADMIN: [
        "users:read",
        "users:create",
        "users:update",
        "users:delete",
        "tasks:read",
        "tasks:create",
        "tasks:update",
        "tasks:delete",
    ],
    UserRole.MANAGER: [
        "users:read",
        "tasks:read",
        "tasks:create",
        "tasks:update",
    ],
    UserRole.MEMBER: ["tasks:read"],
}


class User(Document):
    name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=5, max_length=255)
    role: UserRole = UserRole.MEMBER
    permissions: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "users"
        indexes = [
            IndexModel([("email", 1)], unique=True),
        ]

    def apply_default_permissions(self) -> None:
        if not self.permissions:
            self.permissions = list(ROLE_PERMISSIONS[self.role])

    def dump_to_response(self) -> dict:
        return {
            "id": str(self.id),
            "name": self.name,
            "email": self.email,
            "role": self.role.value,
            "permissions": self.permissions,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
