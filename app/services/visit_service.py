from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException
from app.models.visit import Visit
from app.models.enrollment import Enrollment
from app.schemas.visit import MarkAttendance
from app.services.subscription_service import SubscriptionService


class VisitService:

    @staticmethod
    async def mark_attendance(db: AsyncSession, data: MarkAttendance) -> Visit:
        # Проверяем, что ученик записан на это занятие
        enrollment_result = await db.execute(
            select(Enrollment).where(
                Enrollment.student_id == data.student_id,
                Enrollment.schedule_id == data.schedule_id,
                Enrollment.status == "active",
            )
        )
        enrollment = enrollment_result.scalar_one_or_none()
        if not enrollment:
            raise HTTPException(
                status_code=400,
                detail="Student is not enrolled in this class",
            )

        # Проверяем дублирование отметки
        dup = await db.execute(
            select(Visit).where(
                Visit.student_id == data.student_id,
                Visit.schedule_id == data.schedule_id,
                Visit.visit_date == data.visit_date,
            )
        )
        if dup.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Attendance already marked for this date")

        # Биллинг: списываем занятие только при статусе "present"
        subscription_id = None
        if data.status == "present":
            subscription = await SubscriptionService.get_active_subscription(db, data.student_id)
            if not subscription:
                raise HTTPException(
                    status_code=400,
                    detail="Student has no active subscription",
                )
            await SubscriptionService.deduct_class(db, subscription)
            subscription_id = subscription.id

        visit = Visit(
            student_id=data.student_id,
            schedule_id=data.schedule_id,
            subscription_id=subscription_id,
            visit_date=data.visit_date,
            status=data.status,
        )
        db.add(visit)
        await db.flush()
        return visit

    @staticmethod
    async def get_student_history(db: AsyncSession, student_id: int) -> list[Visit]:
        result = await db.execute(
            select(Visit)
            .where(Visit.student_id == student_id)
            .order_by(Visit.visit_date.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def get_schedule_visits(db: AsyncSession, schedule_id: int, visit_date) -> list[Visit]:
        result = await db.execute(
            select(Visit).where(
                Visit.schedule_id == schedule_id,
                Visit.visit_date == visit_date,
            )
        )
        return list(result.scalars().all())
