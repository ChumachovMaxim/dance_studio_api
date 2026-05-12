from pydantic import BaseModel, field_validator
from typing import Optional, Literal
from datetime import time

DayOfWeek = Literal["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


class ScheduleCreate(BaseModel):
    day_of_week: DayOfWeek
    time_slot: time
    teacher_id: Optional[int] = None
    dance_style: str
    max_capacity: int
    location: Optional[str] = None

    @field_validator("max_capacity")
    @classmethod
    def positive_capacity(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("max_capacity must be > 0")
        return v


class ScheduleUpdate(BaseModel):
    day_of_week: Optional[DayOfWeek] = None
    time_slot: Optional[time] = None
    teacher_id: Optional[int] = None
    dance_style: Optional[str] = None
    max_capacity: Optional[int] = None
    location: Optional[str] = None


class ScheduleOut(BaseModel):
    id: int
    day_of_week: str
    time_slot: time
    teacher_id: Optional[int]
    dance_style: str
    max_capacity: int
    location: Optional[str]
    enrolled_count: Optional[int] = None  # вычисляется в сервисе

    model_config = {"from_attributes": True}
