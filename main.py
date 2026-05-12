from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager
import os

from app.core.database import create_tables
# Импортируем все модели, чтобы SQLAlchemy их зарегистрировал
import app.models  # noqa: F401

from app.routers import auth, student, teacher, admin, director, public, backup


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Создаём таблицы при старте (для разработки; в проде — Alembic)."""
    await create_tables()
    yield


app = FastAPI(
    title="Dance Studio API",
    description=(
        "Онлайн-сервис управления танцевальной студией.\n\n"
        "**Роли:** `student` | `teacher` | `admin` | `director`\n\n"
        "Авторизация: Bearer JWT — нажмите **Authorize** и введите токен из `/api/auth/login`."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# CORS (для фронтенда)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем роутеры
app.include_router(auth.router)
app.include_router(public.router)
app.include_router(student.router)
app.include_router(teacher.router)
app.include_router(admin.router)
app.include_router(director.router)
app.include_router(backup.router)

# Статика и шаблоны
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse, tags=["Frontend"])
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/dashboard", response_class=HTMLResponse, tags=["Frontend"])
async def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})
