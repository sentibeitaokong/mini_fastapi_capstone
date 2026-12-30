import asyncio
from collections.abc import AsyncIterable
from contextlib import asynccontextmanager
from typing import Any

db: dict[str, Any] = {"connected": False, "users": []}


@asynccontextmanager
async def lifespan() -> AsyncIterable[str, Any]:
    await asyncio.sleep(1)
    db["connected"] = True
    db["users"] = []
    try:
        yield db
    finally:
        await asyncio.sleep(1)
        db["users"].clear()
        db["connected"] = False
