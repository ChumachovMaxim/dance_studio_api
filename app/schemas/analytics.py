from pydantic import BaseModel
from typing import List
from decimal import Decimal


class RevenueReport(BaseModel):
    period: str
    total_revenue: Decimal
    subscriptions_sold: int


class HallLoadReport(BaseModel):
    schedule_id: int
    day_of_week: str
    time_slot: str
    dance_style: str
    max_capacity: int
    enrolled: int
    load_percent: float


class TeacherEfficiencyReport(BaseModel):
    teacher_id: int
    teacher_name: str
    total_classes: int
    total_students: int
    avg_attendance_rate: float


class RetentionReport(BaseModel):
    month: str
    new_students: int
    returning_students: int
    churned_students: int
    retention_rate: float
