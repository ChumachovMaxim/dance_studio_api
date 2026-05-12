from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import create_access_token, get_current_user
from app.schemas.auth import TokenResponse, RegisterRequest
from app.schemas.user import StudentCreate, TeacherCreate, StudentOut, TeacherOut
from app.services.user_service import UserService

router = APIRouter(prefix="/api/auth", tags=["Auth"])


@router.post("/login", response_model=TokenResponse, summary="Получить JWT-токен")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    user = await UserService.authenticate(db, form_data.username, form_data.password)
    token = create_access_token({"sub": str(user.id), "role": user.role})
    return TokenResponse(access_token=token, role=user.role, user_id=user.id)


@router.post("/register", summary="Регистрация нового пользователя")
async def register(data: RegisterRequest, db: AsyncSession = Depends(get_db)):
    user = await UserService.register(db, data)
    return {"id": user.id, "login": user.login, "role": user.role}


@router.post(
    "/register/student-profile",
    response_model=StudentOut,
    summary="Создать профиль ученика (после регистрации)",
)
async def create_student_profile(
    data: StudentCreate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    student = await UserService.create_student_profile(db, current_user.id, data)
    return student


@router.post(
    "/register/teacher-profile",
    response_model=TeacherOut,
    summary="Создать профиль преподавателя (после регистрации)",
)
async def create_teacher_profile(
    data: TeacherCreate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    teacher = await UserService.create_teacher_profile(db, current_user.id, data)
    return teacher


@router.get("/me", summary="Текущий пользователь")
async def me(current_user=Depends(get_current_user)):
    return {"id": current_user.id, "login": current_user.login, "role": current_user.role}
