import functools
from collections.abc import Awaitable, Callable
from typing import Any

from pydantic import BaseModel, ValidationError

RouterHandle = Callable[[dict[str, Any] | None], Awaitable[dict[str, Any]]]
ROUTES: dict[tuple[str, str], RouterHandle] = {}


def route(
    method: str, path: str, *, req_model: type[BaseModel] | None = None
) -> Callable[[Callable[..., Awaitable[Any]]], RouterHandle]:
    def decorator(func: Callable[..., Awaitable[Any]]) -> RouterHandle:
        @functools.wraps(func)
        async def wrapper(raw_body: dict[str, Any] | None = None) -> dict[str, Any]:
            if req_model is not None:
                try:
                    req = req_model.model_validate(raw_body or {})
                except ValidationError as exc:
                    return {"code": 422, "errors": exc.errors()}
                data = await func(req)
                return {"code": 200, "data": data}
            data = await func()
            return {"code": 200, "data": data}

        ROUTES[(method.upper(), path)] = wrapper
        return wrapper

    return decorator


async def dispatch(
    method: str,
    path: str,
    raw_body: dict[str, Any] | None = None,
) -> dict[str, Any]:
    handler = ROUTES.get((method.upper(), path))
    if handler is None:
        return {"code": 404, "detail": f"Route {method.upper()} {path} not found"}
    return await handler(raw_body)
