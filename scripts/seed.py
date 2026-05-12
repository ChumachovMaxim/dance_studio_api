"""
Seed script — заполняет БД тестовыми данными.

Запуск локально:
    python scripts/seed.py

Запуск в Docker:
    docker compose exec api python scripts/seed.py
"""

import asyncio
import sys
import os
from datetime import date, timedelta
from decimal import Decimal

# Добавляем корень проекта в sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal, create_tables
from app.core.security import hash_password
from app.models.user import User
from app.models.student import Student
from app.models.teacher import Teacher
from app.models.studio import Studio
from app.models.schedule import Schedule
from app.models.subscription import SubscriptionType, Subscription
from app.models.enrollment import Enrollment
from app.models.discount import Discount
import app.models  # noqa — регистрирует все модели


# ── Цвета для вывода ──────────────────────────────────────────────────────────
GREEN  = "\033[92m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
RESET  = "\033[0m"
BOLD   = "\033[1m"

def ok(msg):   print(f"  {GREEN}✓{RESET}  {msg}")
def info(msg): print(f"  {CYAN}→{RESET}  {msg}")
def head(msg): print(f"\n{BOLD}{YELLOW}{msg}{RESET}")


async def seed():
    await create_tables()

    async with AsyncSessionLocal() as db:
        # ── 1. Пользователи ───────────────────────────────────────────────────
        head("👤  Создаём пользователей")

        users_data = [
            # login,          password,    role
            ("director",      "director123",  "director"),
            ("admin",         "admin123",     "admin"),
            ("teacher_anna",  "teacher123",   "teacher"),
            ("teacher_boris", "teacher123",   "teacher"),
            ("student_ivan",  "student123",   "student"),
            ("student_maria", "student123",   "student"),
            ("student_alex",  "student123",   "student"),
            ("student_olga",  "student123",   "student"),
        ]

        users = {}
        for login, password, role in users_data:
            # Проверяем, не существует ли уже
            from sqlalchemy import select
            existing = await db.execute(select(User).where(User.login == login))
            if existing.scalar_one_or_none():
                info(f"Пользователь '{login}' уже существует, пропускаем")
                result = await db.execute(select(User).where(User.login == login))
                users[login] = result.scalar_one()
                continue
            u = User(login=login, password=hash_password(password), role=role)
            db.add(u)
            await db.flush()
            users[login] = u
            ok(f"{role:12s}  login={login!r:20s}  password={password!r}")

        # ── 2. Профили преподавателей ─────────────────────────────────────────
        head("🎓  Создаём профили преподавателей")

        from sqlalchemy import select
        teachers_data = [
            ("teacher_anna",  "Анна",   "Иванова",   "Латиноамериканские танцы", 7, "Чемпионка России по сальсе 2018"),
            ("teacher_boris", "Борис",  "Петров",    "Хип-хоп и брейкданс",      5, "Участник международных баттлов"),
        ]
        teachers = {}
        for login, fn, ln, spec, exp, bio in teachers_data:
            u = users[login]
            ex = await db.execute(select(Teacher).where(Teacher.user_id == u.id))
            if ex.scalar_one_or_none():
                info(f"Профиль преподавателя '{login}' уже существует")
                res = await db.execute(select(Teacher).where(Teacher.user_id == u.id))
                teachers[login] = res.scalar_one()
                continue
            t = Teacher(user_id=u.id, first_name=fn, last_name=ln,
                        specialization=spec, experience_years=exp, bio=bio)
            db.add(t)
            await db.flush()
            teachers[login] = t
            ok(f"{fn} {ln} — {spec}")

        # ── 3. Профили учеников ───────────────────────────────────────────────
        head("🧑‍🎓  Создаём профили учеников")

        students_data = [
            ("student_ivan",  "Иван",   "Смирнов",   "ivan@example.com",   "+79001112233", date(1998, 5, 12)),
            ("student_maria", "Мария",  "Козлова",   "maria@example.com",  "+79002223344", date(2001, 8, 25)),
            ("student_alex",  "Алексей","Новиков",   "alex@example.com",   "+79003334455", date(1995, 3, 7)),
            ("student_olga",  "Ольга",  "Морозова",  "olga@example.com",   "+79004445566", date(2000, 11, 30)),
        ]
        students = {}
        for login, fn, ln, email, phone, bdate in students_data:
            u = users[login]
            ex = await db.execute(select(Student).where(Student.user_id == u.id))
            if ex.scalar_one_or_none():
                info(f"Профиль ученика '{login}' уже существует")
                res = await db.execute(select(Student).where(Student.user_id == u.id))
                students[login] = res.scalar_one()
                continue
            s = Student(user_id=u.id, first_name=fn, last_name=ln,
                        email=email, phone=phone, birth_date=bdate)
            db.add(s)
            await db.flush()
            students[login] = s
            ok(f"{fn} {ln} <{email}>")

        # ── 4. Залы ───────────────────────────────────────────────────────────
        head("🏢  Создаём залы")

        studios_data = [
            ("ул. Ленина, 10, зал 1", "+74951234567", 30, "Большой зал с зеркалами и паркетом"),
            ("ул. Ленина, 10, зал 2", "+74951234568", 15, "Малый зал для индивидуальных занятий"),
            ("пр. Мира, 5",           "+74959876543", 25, "Студия современного танца"),
        ]
        studios = []
        ex = await db.execute(select(Studio))
        if ex.scalars().all():
            info("Залы уже существуют, пропускаем")
            res = await db.execute(select(Studio))
            studios = list(res.scalars().all())
        else:
            for addr, phone, cap, desc in studios_data:
                st = Studio(address=addr, phone=phone, capacity=cap, description=desc,
                            social_media={"vk": "https://vk.com/dancestudio", "instagram": "@dancestudio"})
                db.add(st)
                await db.flush()
                studios.append(st)
                ok(f"{addr} (вместимость: {cap})")

        # ── 5. Расписание ─────────────────────────────────────────────────────
        head("📅  Создаём расписание")

        from datetime import time
        schedules_data = [
            # day,       time,          teacher_key,     style,              max, location
            ("Monday",   time(10, 0),  "teacher_anna",  "Сальса",           12,  "Зал 1"),
            ("Monday",   time(18, 0),  "teacher_anna",  "Бачата",           10,  "Зал 1"),
            ("Tuesday",  time(19, 0),  "teacher_boris", "Хип-хоп",          15,  "Зал 3"),
            ("Wednesday",time(10, 0),  "teacher_anna",  "Сальса",           12,  "Зал 1"),
            ("Wednesday",time(20, 0),  "teacher_boris", "Брейкданс",        10,  "Зал 2"),
            ("Thursday", time(18, 30), "teacher_anna",  "Латина",           12,  "Зал 1"),
            ("Friday",   time(19, 0),  "teacher_boris", "Хип-хоп",          15,  "Зал 3"),
            ("Saturday", time(11, 0),  "teacher_anna",  "Сальса (открытый)",20,  "Зал 1"),
            ("Saturday", time(13, 0),  "teacher_boris", "Брейкданс",        10,  "Зал 2"),
            ("Sunday",   time(12, 0),  "teacher_anna",  "Бачата",           10,  "Зал 1"),
        ]
        schedules = []
        ex = await db.execute(select(Schedule))
        if ex.scalars().all():
            info("Расписание уже существует, пропускаем")
            res = await db.execute(select(Schedule))
            schedules = list(res.scalars().all())
        else:
            for day, t, teacher_key, style, max_cap, loc in schedules_data:
                sc = Schedule(
                    day_of_week=day,
                    time_slot=t,
                    teacher_id=teachers[teacher_key].id,
                    dance_style=style,
                    max_capacity=max_cap,
                    location=loc,
                )
                db.add(sc)
                await db.flush()
                schedules.append(sc)
                ok(f"{day:12s} {str(t):8s}  {style:25s}  тренер: {teacher_key}")

        # ── 6. Типы абонементов ───────────────────────────────────────────────
        head("🎫  Создаём типы абонементов")

        sub_types_data = [
            ("Разовое занятие",  1,    30,  Decimal("500.00")),
            ("4 занятия",        4,    30,  Decimal("1800.00")),
            ("8 занятий",        8,    60,  Decimal("3200.00")),
            ("12 занятий",       12,   90,  Decimal("4500.00")),
            ("16 занятий",       16,   90,  Decimal("5600.00")),
            ("Безлимит (месяц)", None, 30,  Decimal("7000.00")),
        ]
        sub_types = []
        ex = await db.execute(select(SubscriptionType))
        if ex.scalars().all():
            info("Типы абонементов уже существуют, пропускаем")
            res = await db.execute(select(SubscriptionType))
            sub_types = list(res.scalars().all())
        else:
            for name, total, days, price in sub_types_data:
                st = SubscriptionType(name=name, total_classes=total,
                                      validity_days=days, price=price)
                db.add(st)
                await db.flush()
                sub_types.append(st)
                classes_str = str(total) if total else "∞"
                ok(f"{name:25s}  занятий: {classes_str:4s}  срок: {days}дн.  цена: {price}₽")

        # ── 7. Скидки ─────────────────────────────────────────────────────────
        head("💸  Создаём скидки")

        today = date.today()
        discounts_data = [
            ("Летняя акция",      "Скидка на лето",          Decimal("10.00"), today, today + timedelta(days=90),  "all"),
            ("Скидка новичкам",   "Первый абонемент -15%",   Decimal("15.00"), today, today + timedelta(days=365), "new_users"),
            ("Студенческая",      "Для студентов",           Decimal("20.00"), today, today + timedelta(days=180), "students"),
        ]
        ex = await db.execute(select(Discount))
        if ex.scalars().all():
            info("Скидки уже существуют, пропускаем")
        else:
            for name, desc, pct, vf, vu, applies in discounts_data:
                d = Discount(name=name, description=desc, discount_percent=pct,
                             valid_from=vf, valid_until=vu, applies_to=applies)
                db.add(d)
                await db.flush()
                ok(f"{name:25s}  -{pct}%  до {vu}")

        # ── 8. Абонементы учеников ────────────────────────────────────────────
        head("📋  Выдаём абонементы ученикам")

        # sub_types: [разовый, 4, 8, 12, 16, безлимит]
        subs_assign = [
            ("student_ivan",  2, Decimal("3200.00")),   # 8 занятий
            ("student_maria", 5, Decimal("7000.00")),   # безлимит
            ("student_alex",  1, Decimal("1800.00")),   # 4 занятия
            ("student_olga",  2, Decimal("3200.00")),   # 8 занятий
        ]
        student_subs = {}
        ex = await db.execute(select(Subscription))
        if ex.scalars().all():
            info("Абонементы уже существуют, пропускаем")
            for login, _, _ in subs_assign:
                s = students[login]
                res = await db.execute(
                    select(Subscription).where(Subscription.student_id == s.id)
                )
                sub = res.scalars().first()
                if sub:
                    student_subs[login] = sub
        else:
            for login, type_idx, price in subs_assign:
                s = students[login]
                st = sub_types[type_idx]
                sub = Subscription(
                    student_id=s.id,
                    subscription_type_id=st.id,
                    classes_left=st.total_classes,
                    start_date=today,
                    end_date=today + timedelta(days=st.validity_days),
                    status="active",
                    price_paid=price,
                )
                db.add(sub)
                await db.flush()
                student_subs[login] = sub
                classes_str = str(st.total_classes) if st.total_classes else "∞"
                ok(f"{login:20s}  тип: {st.name:25s}  осталось: {classes_str}")

        # ── 9. Записи на занятия ──────────────────────────────────────────────
        head("✍️   Записываем учеников на занятия")

        enrollments_data = [
            # student_login, schedule_index
            ("student_ivan",  0),   # Сальса пн 10:00
            ("student_ivan",  2),   # Хип-хоп вт 19:00
            ("student_maria", 0),   # Сальса пн 10:00
            ("student_maria", 1),   # Бачата пн 18:00
            ("student_maria", 7),   # Сальса сб 11:00
            ("student_alex",  2),   # Хип-хоп вт 19:00
            ("student_alex",  4),   # Брейкданс ср 20:00
            ("student_olga",  1),   # Бачата пн 18:00
            ("student_olga",  5),   # Латина чт 18:30
        ]
        ex = await db.execute(select(Enrollment))
        if ex.scalars().all():
            info("Записи уже существуют, пропускаем")
        else:
            for login, sched_idx in enrollments_data:
                if sched_idx >= len(schedules):
                    continue
                s = students[login]
                sc = schedules[sched_idx]
                enr = Enrollment(student_id=s.id, schedule_id=sc.id, status="active")
                db.add(enr)
                await db.flush()
                ok(f"{login:20s}  → {sc.dance_style:25s} ({sc.day_of_week} {sc.time_slot})")

        await db.commit()

    # ── Итог ──────────────────────────────────────────────────────────────────
    print(f"\n{BOLD}{GREEN}{'─'*55}")
    print("  ✅  База данных успешно заполнена тестовыми данными!")
    print(f"{'─'*55}{RESET}")
    print(f"""
{BOLD}Тестовые аккаунты:{RESET}

  Роль          Логин             Пароль
  ──────────────────────────────────────────
  director      director          director123
  admin         admin             admin123
  teacher       teacher_anna      teacher123
  teacher       teacher_boris     teacher123
  student       student_ivan      student123
  student       student_maria     student123
  student       student_alex      student123
  student       student_olga      student123

{BOLD}Открыть приложение:{RESET}  http://localhost:8000
{BOLD}Swagger API:{RESET}         http://localhost:8000/docs
""")


if __name__ == "__main__":
    asyncio.run(seed())
