"""
Роутер для роли АДМИНИСТРАТОР:
- управление пользователями (создание, редактирование, удаление)
- управление профилями учеников и преподавателей
- управление расписанием
- управление залами (studios)
- продажа абонементов
- управление скидками
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from app.core.database import get_db
from app.core.security import require_roles, hash_password
from app.models.user import User
from app.models.student import Student
from app.models.teacher import Teacher
from app.models.studio import Studio
from app.models.discount import Discount
from app.schemas.schedule import ScheduleCreate, ScheduleUpdate, ScheduleOut
from app.schemas.studio import StudioCreate, StudioUpdate, StudioOut
from app.schemas.subscription import (
    SubscriptionTypeCreate, SubscriptionTypeOut,
    SubscriptionSell, SubscriptionOut, SubscriptionStatusUpdate,
)
from app.schemas.discount import DiscountCreate, DiscountOut
from app.schemas.user import (
    UserOut, StudentCreate, StudentUpdate, StudentOut,
    TeacherCreate, TeacherUpdate, TeacherOut,
)
from app.schemas.auth import RegisterRequest
from app.services.schedule_service import ScheduleService
from app.services.subscription_service import SubscriptionService
from app.services.user_service import UserService
from pydantic import BaseModel
from typing import Literal


router = APIRouter(prefix="/api/admin", tags=["Admin"])


# ═══════════════════════════════════════════════════════════════════════════
#  ПОЛЬЗОВАТЕЛИ
# ═══════════════════════════════════════════════════════════════════════════

class UserCreate(BaseModel):
    login: str
    password: str
    role: Literal["student", "teacher", "admin", "director"]


class UserUpdate(BaseModel):
    login: Optional[str] = None
    password: Optional[str] = None
    role: Optional[Literal["student", "teacher", "admin", "director"]] = None


@router.get("/users", response_model=list[UserOut], summary="Все пользователи")
async def list_users(
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    return await UserService.list_all_users(db)


@router.post("/users", response_model=UserOut, summary="Создать пользователя")
async def create_user(
    data: UserCreate,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    existing = await db.execute(select(User).where(User.login == data.login))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Логин уже занят")
    user = User(login=data.login, password=hash_password(data.password), role=data.role)
    db.add(user)
    await db.flush()
    return user


@router.put("/users/{user_id}", response_model=UserOut, summary="Обновить пользователя")
async def update_user(
    user_id: int,
    data: UserUpdate,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if data.login:
        dup = await db.execute(select(User).where(User.login == data.login, User.id != user_id))
        if dup.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Логин уже занят")
        user.login = data.login
    if data.password:
        user.password = hash_password(data.password)
    if data.role:
        user.role = data.role
    await db.flush()
    return user


@router.delete("/users/{user_id}", summary="Удалить пользователя")
async def delete_user(
    user_id: int,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Нельзя удалить самого себя")
    await db.delete(user)
    return {"detail": "User deleted"}


# ═══════════════════════════════════════════════════════════════════════════
#  УЧЕНИКИ
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/students", response_model=list[StudentOut], summary="Все ученики")
async def list_students(
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Student).order_by(Student.last_name))
    return list(result.scalars().all())


@router.get("/students/{student_id}", response_model=StudentOut, summary="Профиль ученика")
async def get_student(
    student_id: int,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Student).where(Student.id == student_id))
    student = result.scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


class StudentCreateFull(BaseModel):
    """Создание ученика вместе с аккаунтом."""
    login: str
    password: str
    first_name: str
    last_name: str
    email: str
    phone: Optional[str] = None
    birth_date: Optional[str] = None


@router.post("/students", response_model=StudentOut, summary="Создать ученика (аккаунт + профиль)")
async def create_student(
    data: StudentCreateFull,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    existing = await db.execute(select(User).where(User.login == data.login))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Логин уже занят")
    email_check = await db.execute(select(Student).where(Student.email == data.email))
    if email_check.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email уже зарегистрирован")

    user = User(login=data.login, password=hash_password(data.password), role="student")
    db.add(user)
    await db.flush()

    from datetime import date
    birth = None
    if data.birth_date:
        try:
            birth = date.fromisoformat(data.birth_date)
        except ValueError:
            pass

    student = Student(
        user_id=user.id,
        first_name=data.first_name,
        last_name=data.last_name,
        email=data.email,
        phone=data.phone,
        birth_date=birth,
    )
    db.add(student)
    await db.flush()
    return student


@router.put("/students/{student_id}", response_model=StudentOut, summary="Обновить профиль ученика")
async def update_student(
    student_id: int,
    data: StudentUpdate,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Student).where(Student.id == student_id))
    student = result.scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(student, field, value)
    await db.flush()
    return student


@router.delete("/students/{student_id}", summary="Удалить ученика")
async def delete_student(
    student_id: int,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Student).where(Student.id == student_id))
    student = result.scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    # Удаляем через user (cascade)
    user_res = await db.execute(select(User).where(User.id == student.user_id))
    user = user_res.scalar_one_or_none()
    if user:
        await db.delete(user)
    else:
        await db.delete(student)
    return {"detail": "Student deleted"}


# ═══════════════════════════════════════════════════════════════════════════
#  ПРЕПОДАВАТЕЛИ
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/teachers", response_model=list[TeacherOut], summary="Все преподаватели")
async def list_teachers(
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Teacher).order_by(Teacher.last_name))
    return list(result.scalars().all())


@router.get("/teachers/{teacher_id}", response_model=TeacherOut, summary="Профиль преподавателя")
async def get_teacher(
    teacher_id: int,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Teacher).where(Teacher.id == teacher_id))
    teacher = result.scalar_one_or_none()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    return teacher


class TeacherCreateFull(BaseModel):
    """Создание преподавателя вместе с аккаунтом."""
    login: str
    password: str
    first_name: str
    last_name: str
    specialization: str
    experience_years: int = 0
    bio: Optional[str] = None


@router.post("/teachers", response_model=TeacherOut, summary="Создать преподавателя (аккаунт + профиль)")
async def create_teacher(
    data: TeacherCreateFull,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    existing = await db.execute(select(User).where(User.login == data.login))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Логин уже занят")

    user = User(login=data.login, password=hash_password(data.password), role="teacher")
    db.add(user)
    await db.flush()

    teacher = Teacher(
        user_id=user.id,
        first_name=data.first_name,
        last_name=data.last_name,
        specialization=data.specialization,
        experience_years=data.experience_years,
        bio=data.bio,
    )
    db.add(teacher)
    await db.flush()
    return teacher


@router.put("/teachers/{teacher_id}", response_model=TeacherOut, summary="Обновить профиль преподавателя")
async def update_teacher(
    teacher_id: int,
    data: TeacherUpdate,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Teacher).where(Teacher.id == teacher_id))
    teacher = result.scalar_one_or_none()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(teacher, field, value)
    await db.flush()
    return teacher


@router.delete("/teachers/{teacher_id}", summary="Удалить преподавателя")
async def delete_teacher(
    teacher_id: int,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Teacher).where(Teacher.id == teacher_id))
    teacher = result.scalar_one_or_none()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    user_res = await db.execute(select(User).where(User.id == teacher.user_id))
    user = user_res.scalar_one_or_none()
    if user:
        await db.delete(user)
    else:
        await db.delete(teacher)
    return {"detail": "Teacher deleted"}


# ═══════════════════════════════════════════════════════════════════════════
#  РАСПИСАНИЕ
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/schedules", summary="Все занятия")
async def list_schedules(
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    return await ScheduleService.list_all(db)


@router.post("/schedules", response_model=ScheduleOut, summary="Создать занятие")
async def create_schedule(
    data: ScheduleCreate,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    return await ScheduleService.create(db, data)


@router.put("/schedules/{schedule_id}", response_model=ScheduleOut, summary="Обновить занятие")
async def update_schedule(
    schedule_id: int,
    data: ScheduleUpdate,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    return await ScheduleService.update(db, schedule_id, data)


@router.delete("/schedules/{schedule_id}", summary="Удалить занятие")
async def delete_schedule(
    schedule_id: int,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    await ScheduleService.delete(db, schedule_id)
    return {"detail": "Schedule deleted"}


# ═══════════════════════════════════════════════════════════════════════════
#  ЗАЛЫ
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/studios", response_model=list[StudioOut], summary="Все залы")
async def list_studios(
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Studio))
    return list(result.scalars().all())


@router.post("/studios", response_model=StudioOut, summary="Добавить зал")
async def create_studio(
    data: StudioCreate,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    studio = Studio(**data.model_dump())
    db.add(studio)
    await db.flush()
    return studio


@router.put("/studios/{studio_id}", response_model=StudioOut, summary="Обновить зал")
async def update_studio(
    studio_id: int,
    data: StudioUpdate,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Studio).where(Studio.id == studio_id))
    studio = result.scalar_one_or_none()
    if not studio:
        raise HTTPException(status_code=404, detail="Studio not found")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(studio, field, value)
    await db.flush()
    return studio


@router.delete("/studios/{studio_id}", summary="Удалить зал")
async def delete_studio(
    studio_id: int,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Studio).where(Studio.id == studio_id))
    studio = result.scalar_one_or_none()
    if not studio:
        raise HTTPException(status_code=404, detail="Studio not found")
    await db.delete(studio)
    return {"detail": "Studio deleted"}


# ═══════════════════════════════════════════════════════════════════════════
#  АБОНЕМЕНТЫ
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/subscription-types", response_model=list[SubscriptionTypeOut], summary="Типы абонементов")
async def list_sub_types(
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    return await SubscriptionService.list_types(db)


@router.post("/subscription-types", response_model=SubscriptionTypeOut, summary="Создать тип абонемента")
async def create_sub_type(
    data: SubscriptionTypeCreate,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    return await SubscriptionService.create_type(db, data)


@router.post("/subscriptions/sell", response_model=SubscriptionOut, summary="Продать абонемент ученику")
async def sell_subscription(
    data: SubscriptionSell,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    return await SubscriptionService.sell(db, data)


@router.patch("/subscriptions/{subscription_id}/status", response_model=SubscriptionOut,
              summary="Изменить статус абонемента")
async def update_subscription_status(
    subscription_id: int,
    data: SubscriptionStatusUpdate,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    return await SubscriptionService.update_status(db, subscription_id, data.status)


# ═══════════════════════════════════════════════════════════════════════════
#  СКИДКИ
# ═══════════════════════════════════════════════════════════════════════════

@router.get("/discounts", response_model=list[DiscountOut], summary="Все скидки")
async def list_discounts(
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Discount))
    return list(result.scalars().all())


@router.post("/discounts", response_model=DiscountOut, summary="Создать скидку")
async def create_discount(
    data: DiscountCreate,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    discount = Discount(**data.model_dump())
    db.add(discount)
    await db.flush()
    return discount


@router.delete("/discounts/{discount_id}", summary="Удалить скидку")
async def delete_discount(
    discount_id: int,
    current_user=Depends(require_roles("admin", "director")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Discount).where(Discount.id == discount_id))
    discount = result.scalar_one_or_none()
    if not discount:
        raise HTTPException(status_code=404, detail="Discount not found")
    await db.delete(discount)
    return {"detail": "Discount deleted"}
