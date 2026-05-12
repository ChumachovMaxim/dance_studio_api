from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from fastapi import HTTPException
from app.models.schedule import Schedule
from app.models.enrollment import Enrollment
from app.schemas.schedule import ScheduleCreate, ScheduleUpdate


class ScheduleService:

    @staticmethod
    async def create(db: AsyncSession, data: ScheduleCreate) -> Schedule:
        schedule = Schedule(**data.model_dump())
        db.add(schedule)
        await db.flush()
        return schedule

    @staticmethod
    async def get_by_id(db: AsyncSession, schedule_id: int) -> Schedule:
        result = await db.execute(select(Schedule).where(Schedule.id == schedule_id))
        obj = result.scalar_one_or_none()
        if not obj:
            raise HTTPException(status_code=404, detail="Schedule not found")
        return obj

    @staticmethod
    async def list_all(db: AsyncSession) -> list[dict]:
        result = await db.execute(
            select(Schedule, func.count(Enrollment.id).label("enrolled_count"))
            .outerjoin(Enrollment, (Enrollment.schedule_id == Schedule.id) & (Enrollment.status == "active"))
            .group_by(Schedule.id)
            .order_by(Schedule.day_of_week, Schedule.time_slot)
        )
        rows = result.all()
        out = []
        for schedule, count in rows:
            d = {c.name: getattr(schedule, c.name) for c in schedule.__table__.columns}
            d["enrolled_count"] = count
            out.append(d)
        return out

    @staticmethod
    async def list_by_teacher(db: AsyncSession, teacher_id: int) -> list[Schedule]:
        result = await db.execute(
            select(Schedule).where(Schedule.teacher_id == teacher_id)
        )
        return list(result.scalars().all())

    @staticmethod
    async def update(db: AsyncSession, schedule_id: int, data: ScheduleUpdate) -> Schedule:
        schedule = await ScheduleService.get_by_id(db, schedule_id)
        for field, value in data.model_dump(exclude_none=True).items():
            setattr(schedule, field, value)
        await db.flush()
        return schedule

    @staticmethod
    async def delete(db: AsyncSession, schedule_id: int) -> None:
        schedule = await ScheduleService.get_by_id(db, schedule_id)
        await db.delete(schedule)

    @staticmethod
    async def get_enrolled_count(db: AsyncSession, schedule_id: int) -> int:
        result = await db.execute(
            select(func.count(Enrollment.id))
            .where(Enrollment.schedule_id == schedule_id, Enrollment.status == "active")
        )
        return result.scalar_one()
