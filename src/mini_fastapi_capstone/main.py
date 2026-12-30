import asyncio
from typing import Any

from mini_fastapi_capstone.core.config import get_settings
from mini_fastapi_capstone.lifespan import db, lifespan
from mini_fastapi_capstone.router import dispatch, route
from mini_fastapi_capstone.services.schemas import CreateUserReq, UserReq


@route("POST", "/users", req_model=CreateUserReq)
async def create_user(req: CreateUserReq) -> dict[str, Any]:
    if not db.get("connected"):
        raise RuntimeError("数据库尚未初始化，请在lifespan上下文运行")
    settings = get_settings()
    users: list[dict[str, Any]] = db["users"]
    safe_user_data = req.model_dump(exclude={"password"})
    resq = UserReq(id=len(users) + 1, app_name=settings.app_name, **safe_user_data)
    record = resq.model_dump()
    users.append(record)
    return record


async def main() -> None:
    async with lifespan():
        ok = await dispatch(
            "POST",
            "/users",
            {
                "username": "Alice",
                "email": "alice@example.com",
                "password": "secret123",
                "role": "admin",
            },
        )
        print("创建成功", ok)
        bad = await dispatch(
            "POST",
            "/users",
            {
                "username": "Alice",
                "email": "alice@example.com",
                "password": "12312",
                "role": "admin",
            },
        )
        print("422密码非法", bad["code"], bad["errors"][0]["loc"])
        missing = await dispatch("GET", "/not-found")
        print("路由不存在", missing)


if __name__ == "__main__":
    asyncio.run(main())
