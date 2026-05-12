from pydantic import BaseModel
from typing import Optional, Literal
from datetime import date, datetime


class MarkAttendance(BaseModel):
    """Тело запроса для отметки посещаемости (преподаватель)."""
    student_id: int
    schedule_id: int
    visit_date: date
    status: Literal["present", "absent", "late"] = "present"


class VisitOut(BaseModel):
    id: int
    student_id: int
    schedule_id: int
    subscription_id: Optional[int]
    visit_date: date
    marked_at: datetime
    status: str

    model_config = {"from_attributes": True}
