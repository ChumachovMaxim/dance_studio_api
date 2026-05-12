from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
from app.models.user import User
from app.models.student import Student
from app.models.teacher import Teacher
from app.core.security import hash_password, verify_password
from app.schemas.auth import RegisterRequest
from app.schemas.user import StudentCreate, TeacherCreate
from fastapi import HTTPException, status


class UserService:

    @staticmethod
    async def get_by_id(db: AsyncSession, user_id: int) -> Optional[User]:
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_login(db: AsyncSession, login: str) -> Optional[User]:
        result = await db.execute(select(User).where(User.login == login))
        return result.scalar_one_or_none()

    @staticmethod
    async def authenticate(db: AsyncSession, login: str, password: str) -> User:
        user = await UserService.get_by_login(db, login)
        if not user or not verify_password(password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect login or password",
            )
        return user

    @staticmethod
    async def register(db: AsyncSession, data: RegisterRequest) -> User:
        existing = await UserService.get_by_login(db, data.login)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Login already taken",
            )
        user = User(
            login=data.login,
            password=hash_password(data.password),
            role=data.role,
        )
        db.add(user)
        await db.flush()  # получаем user.id до commit
        return user

    @staticmethod
    async def create_student_profile(db: AsyncSession, user_id: int, data: StudentCreate) -> Student:
        # Проверяем уникальность email
        result = await db.execute(select(Student).where(Student.email == data.email))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Email already registered")
        student = Student(user_id=user_id, **data.model_dump())
        db.add(student)
        await db.flush()
        return student

    @staticmethod
    async def create_teacher_profile(db: AsyncSession, user_id: int, data: TeacherCreate) -> Teacher:
        teacher = Teacher(user_id=user_id, **data.model_dump())
        db.add(teacher)
        await db.flush()
        return teacher

    @staticmethod
    async def get_student_by_user_id(db: AsyncSession, user_id: int) -> Optional[Student]:
        result = await db.execute(select(Student).where(Student.user_id == user_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_teacher_by_user_id(db: AsyncSession, user_id: int) -> Optional[Teacher]:
        result = await db.execute(select(Teacher).where(Teacher.user_id == user_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def list_all_users(db: AsyncSession) -> list[User]:
        result = await db.execute(select(User).order_by(User.id))
        return list(result.scalars().all())
