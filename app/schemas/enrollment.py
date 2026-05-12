from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime


class EnrollmentCreate(BaseModel):
    schedule_id: int


class EnrollmentOut(BaseModel):
    id: int
    student_id: int
    schedule_id: int
    enrollment_date: datetime
    status: str

    model_config = {"from_attributes": True}


class EnrollmentStatusUpdate(BaseModel):
    status: Literal["active", "canceled"]
