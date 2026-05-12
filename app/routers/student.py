"""
Роутер для роли УЧЕНИК:
- просмотр своего расписания
- остаток занятий по абонементу
- история посещений
- онлайн-запись на занятие / отмена
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import require_roles
from app.schemas.enrollment import EnrollmentCreate, EnrollmentOut
from app.schemas.visit import VisitOut
from app.schemas.subscription import SubscriptionOut
from app.services.user_service import UserService
from app.services.enrollment_service import EnrollmentService
from app.services.visit_service import VisitService
from app.services.subscription_service import SubscriptionService
from fastapi import HTTPException

router = APIRouter(prefix="/api/student", tags=["Student"])


@router.get("/schedule", summary="Моё расписание (записанные занятия)")
async def my_schedule(
    current_user=Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    student = await UserService.get_student_by_user_id(db, current_user.id)
    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")
    enrollments = await EnrollmentService.list_by_student(db, student.id)
    return enrollments


@router.get("/subscriptions", response_model=list[SubscriptionOut], summary="Мои абонементы")
async def my_subscriptions(
    current_user=Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    student = await UserService.get_student_by_user_id(db, current_user.id)
    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")
    return await SubscriptionService.list_by_student(db, student.id)


@router.get("/subscriptions/active", response_model=SubscriptionOut, summary="Активный абонемент")
async def active_subscription(
    current_user=Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    student = await UserService.get_student_by_user_id(db, current_user.id)
    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")
    sub = await SubscriptionService.get_active_subscription(db, student.id)
    if not sub:
        raise HTTPException(status_code=404, detail="No active subscription")
    return sub


@router.get("/visits", response_model=list[VisitOut], summary="История посещений")
async def visit_history(
    current_user=Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    student = await UserService.get_student_by_user_id(db, current_user.id)
    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")
    return await VisitService.get_student_history(db, student.id)


@router.post("/enroll", response_model=EnrollmentOut, summary="Записаться на занятие")
async def enroll(
    data: EnrollmentCreate,
    current_user=Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    student = await UserService.get_student_by_user_id(db, current_user.id)
    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")
    return await EnrollmentService.enroll(db, student.id, data)


@router.delete("/enroll/{enrollment_id}", response_model=EnrollmentOut, summary="Отменить запись")
async def cancel_enrollment(
    enrollment_id: int,
    current_user=Depends(require_roles("student")),
    db: AsyncSession = Depends(get_db),
):
    student = await UserService.get_student_by_user_id(db, current_user.id)
    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")
    return await EnrollmentService.cancel(db, enrollment_id, student.id)
