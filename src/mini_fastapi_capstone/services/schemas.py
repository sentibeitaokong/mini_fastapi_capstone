from enum import StrEnum

from pydantic import BaseModel, Field, field_validator


class Role(StrEnum):
    ADMIN = "admin"
    MEMBER = "member"
    GUEST = "guest"


class CreateUserReq(BaseModel):
    username: str = Field(min_length=2, max_length=32)
    email: str
    password: str
    role: Role = Role.MEMBER

    @field_validator("password", mode="before")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8 or not any(ch.isdigit() for ch in v):
            raise ValueError("密码至少8位且必须为数字")
        return v


class UserReq(BaseModel):
    id: int
    username: str
    email: str
    role: Role
    app_name: str
