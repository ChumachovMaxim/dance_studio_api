from pydantic import BaseModel, field_validator
from typing import Literal


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    user_id: int


class RegisterRequest(BaseModel):
    login: str
    password: str
    role: Literal["student", "teacher", "admin", "director"]

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters")
        return v
