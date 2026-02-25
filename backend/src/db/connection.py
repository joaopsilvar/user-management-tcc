import asyncio

from beanie import init_beanie
from pymongo import AsyncMongoClient

from src.core import settings
from src.models import Task, User


_client: AsyncMongoClient | None = None
_lock = asyncio.Lock()


async def init_database() -> None:
    global _client

    async with _lock:
        if _client is not None:
            return

        _client = AsyncMongoClient(settings.mongodb_uri)

        await init_beanie(
            database=_client[settings.mongodb_db_name],
            document_models=[User, Task],
        )
