"""
Роутер для роли ПРЕПОДАВАТЕЛЬ:
- просмотр личного расписания
- отметка посещаемости учеников
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date
from app.core.database import get_db
from app.core.security import require_roles
from app.schemas.visit import MarkAttendance, VisitOut
from app.services.user_service import UserService
from app.services.schedule_service import ScheduleService
from app.services.visit_service import VisitService
from app.services.enrollment_service import EnrollmentService
from fastapi import HTTPException

router = APIRouter(prefix="/api/teacher", tags=["Teacher"])


@router.get("/schedule", summary="Моё расписание")
async def my_schedule(
    current_user=Depends(require_roles("teacher")),
    db: AsyncSession = Depends(get_db),
):
    teacher = await UserService.get_teacher_by_user_id(db, current_user.id)
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher profile not found")
    return await ScheduleService.list_by_teacher(db, teacher.id)


@router.get("/schedule/{schedule_id}/students", summary="Список учеников на занятии")
async def students_in_class(
    schedule_id: int,
    current_user=Depends(require_roles("teacher")),
    db: AsyncSession = Depends(get_db),
):
    teacher = await UserService.get_teacher_by_user_id(db, current_user.id)
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher profile not found")
    # Проверяем, что это занятие принадлежит данному тренеру
    schedule = await ScheduleService.get_by_id(db, schedule_id)
    if schedule.teacher_id != teacher.id:
        raise HTTPException(status_code=403, detail="This class does not belong to you")
    return await EnrollmentService.list_by_schedule(db, schedule_id)


@router.post("/attendance", response_model=VisitOut, summary="Отметить посещаемость")
async def mark_attendance(
    data: MarkAttendance,
    current_user=Depends(require_roles("teacher")),
    db: AsyncSession = Depends(get_db),
):
    teacher = await UserService.get_teacher_by_user_id(db, current_user.id)
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher profile not found")
    # Проверяем принадлежность занятия
    schedule = await ScheduleService.get_by_id(db, data.schedule_id)
    if schedule.teacher_id != teacher.id:
        raise HTTPException(status_code=403, detail="This class does not belong to you")
    return await VisitService.mark_attendance(db, data)


@router.get(
    "/schedule/{schedule_id}/visits",
    response_model=list[VisitOut],
    summary="Посещаемость занятия за дату",
)
async def class_visits(
    schedule_id: int,
    visit_date: date,
    current_user=Depends(require_roles("teacher")),
    db: AsyncSession = Depends(get_db),
):
    teacher = await UserService.get_teacher_by_user_id(db, current_user.id)
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher profile not found")
    schedule = await ScheduleService.get_by_id(db, schedule_id)
    if schedule.teacher_id != teacher.id:
        raise HTTPException(status_code=403, detail="This class does not belong to you")
    return await VisitService.get_schedule_visits(db, schedule_id, visit_date)
