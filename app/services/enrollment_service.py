from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from fastapi import HTTPException
from app.models.enrollment import Enrollment
from app.models.schedule import Schedule
from app.schemas.enrollment import EnrollmentCreate
from app.services.subscription_service import SubscriptionService


class EnrollmentService:

    @staticmethod
    async def enroll(db: AsyncSession, student_id: int, data: EnrollmentCreate) -> Enrollment:
        # Проверяем активный абонемент
        subscription = await SubscriptionService.get_active_subscription(db, student_id)
        if not subscription:
            raise HTTPException(
                status_code=400,
                detail="No active subscription. Please purchase a subscription first.",
            )

        # Проверяем, не записан ли уже
        existing = await db.execute(
            select(Enrollment).where(
                Enrollment.student_id == student_id,
                Enrollment.schedule_id == data.schedule_id,
                Enrollment.status == "active",
            )
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Already enrolled in this class")

        # Проверяем вместимость
        schedule_result = await db.execute(
            select(Schedule).where(Schedule.id == data.schedule_id)
        )
        schedule = schedule_result.scalar_one_or_none()
        if not schedule:
            raise HTTPException(status_code=404, detail="Schedule not found")

        count_result = await db.execute(
            select(func.count(Enrollment.id)).where(
                Enrollment.schedule_id == data.schedule_id,
                Enrollment.status == "active",
            )
        )
        enrolled_count = count_result.scalar_one()
        if enrolled_count >= schedule.max_capacity:
            raise HTTPException(status_code=400, detail="Class is full")

        enrollment = Enrollment(student_id=student_id, schedule_id=data.schedule_id)
        db.add(enrollment)
        await db.flush()
        return enrollment

    @staticmethod
    async def cancel(db: AsyncSession, enrollment_id: int, student_id: int) -> Enrollment:
        result = await db.execute(
            select(Enrollment).where(
                Enrollment.id == enrollment_id,
                Enrollment.student_id == student_id,
            )
        )
        enrollment = result.scalar_one_or_none()
        if not enrollment:
            raise HTTPException(status_code=404, detail="Enrollment not found")
        enrollment.status = "canceled"
        await db.flush()
        return enrollment

    @staticmethod
    async def list_by_student(db: AsyncSession, student_id: int) -> list[Enrollment]:
        result = await db.execute(
            select(Enrollment)
            .where(Enrollment.student_id == student_id)
            .order_by(Enrollment.enrollment_date.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def list_by_schedule(db: AsyncSession, schedule_id: int) -> list[Enrollment]:
        result = await db.execute(
            select(Enrollment)
            .where(Enrollment.schedule_id == schedule_id, Enrollment.status == "active")
        )
        return list(result.scalars().all())
