from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import date
import calendar
from decimal import Decimal
from app.models.subscription import Subscription
from app.models.visit import Visit
from app.models.schedule import Schedule
from app.models.teacher import Teacher
from app.models.enrollment import Enrollment
from app.schemas.analytics import (
    RevenueReport, HallLoadReport, TeacherEfficiencyReport, RetentionReport
)


class AnalyticsService:

    @staticmethod
    async def revenue_report(db: AsyncSession, year: int, month: int) -> RevenueReport:
        first_day = date(year, month, 1)
        last_day  = date(year, month, calendar.monthrange(year, month)[1])
        result = await db.execute(
            select(
                func.sum(Subscription.price_paid).label("total"),
                func.count(Subscription.id).label("count"),
            ).where(
                func.date(Subscription.created_at) >= first_day,
                func.date(Subscription.created_at) <= last_day,
            )
        )
        row = result.one()
        return RevenueReport(
            period=f"{year}-{month:02d}",
            total_revenue=row.total or Decimal("0"),
            subscriptions_sold=row.count or 0,
        )

    @staticmethod
    async def hall_load_report(db: AsyncSession) -> list[HallLoadReport]:
        result = await db.execute(
            select(
                Schedule,
                func.count(Enrollment.id).label("enrolled"),
            )
            .outerjoin(Enrollment, (Enrollment.schedule_id == Schedule.id) & (Enrollment.status == "active"))
            .group_by(Schedule.id)
            .order_by(Schedule.day_of_week, Schedule.time_slot)
        )
        rows = result.all()
        out = []
        for schedule, enrolled in rows:
            load = (enrolled / schedule.max_capacity * 100) if schedule.max_capacity else 0
            out.append(HallLoadReport(
                schedule_id=schedule.id,
                day_of_week=schedule.day_of_week,
                time_slot=str(schedule.time_slot),
                dance_style=schedule.dance_style,
                max_capacity=schedule.max_capacity,
                enrolled=enrolled,
                load_percent=round(load, 1),
            ))
        return out

    @staticmethod
    async def teacher_efficiency(db: AsyncSession) -> list[TeacherEfficiencyReport]:
        # Количество занятий и уникальных учеников на каждого тренера
        result = await db.execute(
            select(
                Teacher.id,
                Teacher.first_name,
                Teacher.last_name,
                func.count(Schedule.id.distinct()).label("total_classes"),
                func.count(Enrollment.student_id.distinct()).label("total_students"),
            )
            .join(Schedule, Schedule.teacher_id == Teacher.id)
            .outerjoin(Enrollment, (Enrollment.schedule_id == Schedule.id) & (Enrollment.status == "active"))
            .group_by(Teacher.id, Teacher.first_name, Teacher.last_name)
        )
        rows = result.all()
        out = []
        for row in rows:
            # Посещаемость = present / (present + absent + late) * 100
            # Считаем все отметки по занятиям этого тренера
            present_result = await db.execute(
                select(func.count(Visit.id))
                .join(Schedule, Visit.schedule_id == Schedule.id)
                .where(Schedule.teacher_id == row.id, Visit.status == "present")
            )
            present_count = present_result.scalar_one() or 0

            total_visits_result = await db.execute(
                select(func.count(Visit.id))
                .join(Schedule, Visit.schedule_id == Schedule.id)
                .where(Schedule.teacher_id == row.id)
            )
            total_visits = total_visits_result.scalar_one() or 0

            # Процент явки: сколько из всех отметок — «присутствовал»
            avg_rate = round(present_count / total_visits * 100, 1) if total_visits > 0 else 0.0

            out.append(TeacherEfficiencyReport(
                teacher_id=row.id,
                teacher_name=f"{row.first_name} {row.last_name}",
                total_classes=row.total_classes,
                total_students=row.total_students,
                avg_attendance_rate=avg_rate,
            ))
        return out

    @staticmethod
    async def retention_report(db: AsyncSession, year: int, month: int) -> RetentionReport:
        """
        Retention считается через подписки:
        - текущий месяц: студенты, купившие абонемент в year/month
        - предыдущий месяц: студенты, купившие абонемент в prev_year/prev_month
        - returning = пересечение
        - new      = только в текущем
        - churned  = только в предыдущем
        """
        from datetime import date as _date
        import calendar

        # Границы текущего месяца
        first_day = _date(year, month, 1)
        last_day  = _date(year, month, calendar.monthrange(year, month)[1])

        # Границы предыдущего месяца
        prev_month = month - 1 if month > 1 else 12
        prev_year  = year if month > 1 else year - 1
        prev_first = _date(prev_year, prev_month, 1)
        prev_last  = _date(prev_year, prev_month, calendar.monthrange(prev_year, prev_month)[1])

        cur_result = await db.execute(
            select(Subscription.student_id.distinct()).where(
                func.date(Subscription.created_at) >= first_day,
                func.date(Subscription.created_at) <= last_day,
            )
        )
        current_ids = set(cur_result.scalars().all())

        prev_result = await db.execute(
            select(Subscription.student_id.distinct()).where(
                func.date(Subscription.created_at) >= prev_first,
                func.date(Subscription.created_at) <= prev_last,
            )
        )
        prev_ids = set(prev_result.scalars().all())

        returning     = len(current_ids & prev_ids)
        new_students  = len(current_ids - prev_ids)
        churned       = len(prev_ids - current_ids)
        retention     = round(returning / len(prev_ids) * 100, 1) if prev_ids else 0.0

        return RetentionReport(
            month=f"{year}-{month:02d}",
            new_students=new_students,
            returning_students=returning,
            churned_students=churned,
            retention_rate=retention,
        )
