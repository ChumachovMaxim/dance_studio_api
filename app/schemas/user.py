from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
from datetime import date


# ── Student ──────────────────────────────────────────────────────────────────

class StudentCreate(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    birth_date: Optional[date] = None


class StudentUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    birth_date: Optional[date] = None


class StudentOut(BaseModel):
    id: int
    user_id: int
    first_name: str
    last_name: str
    email: str
    phone: Optional[str]
    birth_date: Optional[date]

    model_config = {"from_attributes": True}


# ── Teacher ───────────────────────────────────────────────────────────────────

class TeacherCreate(BaseModel):
    first_name: str
    last_name: str
    specialization: str
    experience_years: int = 0
    bio: Optional[str] = None

    @field_validator("experience_years")
    @classmethod
    def non_negative(cls, v: int) -> int:
        if v < 0:
            raise ValueError("experience_years must be >= 0")
        return v


class TeacherUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    specialization: Optional[str] = None
    experience_years: Optional[int] = None
    bio: Optional[str] = None


class TeacherOut(BaseModel):
    id: int
    user_id: int
    first_name: str
    last_name: str
    specialization: str
    experience_years: int
    bio: Optional[str]

    model_config = {"from_attributes": True}


# ── User (admin view) ─────────────────────────────────────────────────────────

class UserOut(BaseModel):
    id: int
    login: str
    role: str

    model_config = {"from_attributes": True}
