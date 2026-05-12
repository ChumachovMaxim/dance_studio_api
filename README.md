# Dance Studio — Система управления танцевальной студией

Полнофункциональное веб-приложение на **FastAPI** для управления танцевальной студией с ролевой моделью RBAC, биллингом абонементов, аналитикой и резервным копированием БД.

---

## Стек

| Слой | Технологии |
|---|---|
| Backend | FastAPI, Pydantic v2, SQLAlchemy 2 (async) |
| База данных | PostgreSQL 16 |
| Безопасность | JWT (python-jose), bcrypt |
| Миграции | Alembic |
| Frontend | Jinja2 + Tailwind CSS (CDN) + Vanilla JS |
| Экспорт | openpyxl (Excel), ReportLab (PDF) |
| Контейнеризация | Docker, Docker Compose |

---

## Быстрый старт

### Docker (рекомендуется)

```bash
git clone <repo-url>
cd FastAPIProject

cp .env.example .env        # настрой при необходимости

docker compose up --build
```

| | |
|---|---|
| Приложение | http://localhost:8000 |
| Swagger API | http://localhost:8000/docs |

После первого запуска поменяй в `docker-compose.yml`:
```yaml
SEED_DB: "false"   # чтобы не перезаписывать данные при рестарте
```

### Локально

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env           # заполни DATABASE_URL

psql -U postgres -c "CREATE DATABASE dance_studio;"
alembic upgrade head
python scripts/seed.py         # базовые тестовые данные
# python scripts/seed_rich.py  # расширенные данные (30 учеников, 900+ посещений)

uvicorn main:app --reload
```

---

## Тестовые аккаунты (после seed)

| Роль | Логин | Пароль |
|---|---|---|
| Директор | `director` | `director123` |
| Администратор | `admin` | `admin123` |
| Преподаватель | `teacher_anna` | `teacher123` |
| Преподаватель | `teacher_boris` | `teacher123` |
| Ученик | `student_ivan` | `student123` |
| Ученик | `student_maria` | `student123` |

---

## Структура проекта

```
├── app/
│   ├── core/           # config, database, security (JWT + bcrypt)
│   ├── models/         # SQLAlchemy ORM модели
│   ├── schemas/        # Pydantic v2 схемы
│   ├── services/       # бизнес-логика
│   ├── routers/        # FastAPI роутеры по ролям
│   ├── fonts/          # DejaVu Sans (кириллица в PDF)
│   ├── static/         # JS, CSS
│   └── templates/      # Jinja2 HTML шаблоны
├── migrations/         # Alembic миграции
├── scripts/
│   ├── seed.py         # базовые тестовые данные
│   └── seed_rich.py    # расширенные тестовые данные
├── Dockerfile
├── docker-compose.yml
├── entrypoint.sh
└── requirements.txt
```

---

## Роли и возможности

### Ученик
- Просмотр расписания и запись на занятия
- Управление своими записями (отмена)
- Просмотр абонементов и остатка занятий
- История посещений

### Преподаватель
- Просмотр личного расписания
- Отметка посещаемости учеников (присутствует / отсутствует / опоздал)

### Администратор
- Управление учениками и преподавателями (CRUD)
- Управление расписанием и залами
- Продажа абонементов со скидками
- Управление пользователями
- Резервное копирование БД (создание дампа / восстановление)

### Директор
- Полный доступ ко всем данным
- Аналитика: выручка, загруженность залов, эффективность тренеров, retention
- Экспорт отчётов в JSON / CSV / Excel / PDF

---

## API

Документация генерируется автоматически:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Авторизация: `Bearer <JWT-токен>` из `/api/auth/login`.

---

## Ключевая бизнес-логика

**Биллинг** — при отметке посещаемости (`POST /api/teacher/attendance`):
1. Проверяется активный абонемент ученика
2. Списывается одно занятие (`classes_left -= 1`)
3. При `classes_left == 0` абонемент блокируется автоматически
4. Безлимитные абонементы (`classes_left = NULL`) не списываются

**Запись на занятие** — блокируется если:
- нет активного абонемента
- группа заполнена (`enrolled >= max_capacity`)
- ученик уже записан

**Резервное копирование** — `pg_dump` → `.sql.gz` → скачивание + сохранение на сервере. Восстановление через загрузку файла.
