"""
seed_rich.py — расширенное заполнение БД реалистичными данными.

Добавляет:
  - 4 преподавателя (2 новых)
  - 30 учеников
  - 16 занятий в расписании
  - абонементы для всех учеников (разные типы)
  - записи на занятия
  - историю посещений за последние 3 месяца
  - продажи абонементов в разные месяцы (для аналитики выручки)

Запуск:
    python scripts/seed_rich.py
    docker compose exec api python scripts/seed_rich.py
"""

import asyncio, sys, os, random
from datetime import date, timedelta, time
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import select, func
from app.core.database import AsyncSessionLocal, create_tables
from app.core.security import hash_password
from app.models.user import User
from app.models.student import Student
from app.models.teacher import Teacher
from app.models.schedule import Schedule
from app.models.subscription import SubscriptionType, Subscription
from app.models.enrollment import Enrollment
from app.models.visit import Visit
from app.models.discount import Discount
import app.models  # noqa

G = "\033[92m"; Y = "\033[93m"; C = "\033[96m"; R = "\033[0m"; B = "\033[1m"
def ok(m):   print(f"  {G}✓{R}  {m}")
def info(m): print(f"  {C}→{R}  {m}")
def head(m): print(f"\n{B}{Y}{m}{R}")

random.seed(42)

# ── Данные ────────────────────────────────────────────────────────────────────

NEW_TEACHERS = [
    ("teacher_elena",  "Елена",    "Соколова",  "Современные танцы",    9,  "Хореограф, участница шоу «Танцы»"),
    ("teacher_dmitry", "Дмитрий",  "Волков",    "Бальные танцы",        12, "Мастер спорта по бальным танцам"),
]

STUDENTS_DATA = [
    ("Александр", "Петров",    "alex.petrov@mail.ru",      "+79001000001", date(1995, 3, 15)),
    ("Мария",     "Сидорова",  "maria.sid@mail.ru",        "+79001000002", date(1998, 7, 22)),
    ("Дмитрий",   "Козлов",    "d.kozlov@gmail.com",       "+79001000003", date(2000, 1, 8)),
    ("Анастасия", "Новикова",  "nastya.nov@yandex.ru",     "+79001000004", date(1997, 11, 30)),
    ("Сергей",    "Морозов",   "s.morozov@mail.ru",        "+79001000005", date(1993, 5, 19)),
    ("Екатерина", "Волкова",   "kate.v@gmail.com",         "+79001000006", date(2001, 9, 3)),
    ("Андрей",    "Лебедев",   "a.lebedev@mail.ru",        "+79001000007", date(1996, 12, 14)),
    ("Ольга",     "Соколова",  "olga.sok@yandex.ru",       "+79001000008", date(1999, 4, 27)),
    ("Николай",   "Попов",     "n.popov@gmail.com",        "+79001000009", date(1994, 8, 6)),
    ("Татьяна",   "Захарова",  "t.zaharova@mail.ru",       "+79001000010", date(2002, 2, 18)),
    ("Иван",      "Кузнецов",  "i.kuznecov@gmail.com",     "+79001000011", date(1997, 6, 25)),
    ("Юлия",      "Орлова",    "julia.orl@yandex.ru",      "+79001000012", date(2000, 10, 11)),
    ("Павел",     "Федоров",   "p.fedorov@mail.ru",        "+79001000013", date(1995, 1, 29)),
    ("Виктория",  "Михайлова", "vika.m@gmail.com",         "+79001000014", date(1998, 3, 7)),
    ("Роман",     "Алексеев",  "r.alekseev@mail.ru",       "+79001000015", date(1993, 7, 16)),
    ("Наталья",   "Яковлева",  "nat.yak@yandex.ru",        "+79001000016", date(2001, 5, 23)),
    ("Артём",     "Андреев",   "artem.and@gmail.com",      "+79001000017", date(1996, 9, 4)),
    ("Ксения",    "Степанова", "ksenia.st@mail.ru",        "+79001000018", date(1999, 12, 31)),
    ("Максим",    "Борисов",   "max.bor@gmail.com",        "+79001000019", date(1994, 4, 13)),
    ("Дарья",     "Никитина",  "dasha.nik@yandex.ru",      "+79001000020", date(2002, 8, 20)),
    ("Евгений",   "Романов",   "evg.rom@mail.ru",          "+79001000021", date(1997, 2, 9)),
    ("Алина",     "Смирнова",  "alina.sm@gmail.com",       "+79001000022", date(2000, 6, 17)),
    ("Владимир",  "Васильев",  "vlad.vas@mail.ru",         "+79001000023", date(1995, 10, 28)),
    ("Полина",    "Павлова",   "polina.pav@yandex.ru",     "+79001000024", date(1998, 1, 5)),
    ("Кирилл",    "Семёнов",   "kirill.sem@gmail.com",     "+79001000025", date(1993, 11, 22)),
    ("Валерия",   "Голубева",  "valeria.gol@mail.ru",      "+79001000026", date(2001, 3, 14)),
    ("Тимур",     "Виноградов","timur.vin@gmail.com",       "+79001000027", date(1996, 7, 1)),
    ("Светлана",  "Зайцева",   "sveta.zay@yandex.ru",      "+79001000028", date(1999, 9, 18)),
    ("Глеб",      "Беляев",    "gleb.bel@mail.ru",         "+79001000029", date(1994, 5, 7)),
    ("Алёна",     "Тарасова",  "alena.tar@gmail.com",      "+79001000030", date(2002, 12, 25)),
]

NEW_SCHEDULES = [
    # day,          time,          teacher_key,      style,                    max, location
    ("Tuesday",  time(10, 0),  "teacher_elena",  "Современный танец",      14,  "Зал 1"),
    ("Tuesday",  time(19, 30), "teacher_dmitry", "Вальс",                  10,  "Зал 2"),
    ("Wednesday",time(11, 0),  "teacher_elena",  "Джаз-фанк",              12,  "Зал 3"),
    ("Thursday", time(10, 0),  "teacher_dmitry", "Танго",                  10,  "Зал 2"),
    ("Thursday", time(20, 0),  "teacher_elena",  "Современный танец",      14,  "Зал 1"),
    ("Friday",   time(10, 0),  "teacher_anna",   "Сальса (продвинутый)",   10,  "Зал 1"),
]


async def get_or_create_user(db, login, password, role):
    res = await db.execute(select(User).where(User.login == login))
    u = res.scalar_one_or_none()
    if u:
        info(f"Пользователь '{login}' уже есть")
        return u
    u = User(login=login, password=hash_password(password), role=role)
    db.add(u); await db.flush()
    return u


async def seed_rich():
    await create_tables()

    async with AsyncSessionLocal() as db:

        # ── 1. Новые преподаватели ────────────────────────────────────────
        head("🎓  Новые преподаватели")
        teachers = {}

        # Загружаем существующих
        for login in ("teacher_anna", "teacher_boris"):
            res = await db.execute(select(User).where(User.login == login))
            u = res.scalar_one_or_none()
            if u:
                res2 = await db.execute(select(Teacher).where(Teacher.user_id == u.id))
                t = res2.scalar_one_or_none()
                if t:
                    teachers[login] = t

        for login, fn, ln, spec, exp, bio in NEW_TEACHERS:
            u = await get_or_create_user(db, login, "teacher123", "teacher")
            res = await db.execute(select(Teacher).where(Teacher.user_id == u.id))
            t = res.scalar_one_or_none()
            if not t:
                t = Teacher(user_id=u.id, first_name=fn, last_name=ln,
                            specialization=spec, experience_years=exp, bio=bio)
                db.add(t); await db.flush()
                ok(f"{fn} {ln} — {spec}")
            else:
                info(f"Профиль '{login}' уже есть")
            teachers[login] = t

        # ── 2. Новые занятия ──────────────────────────────────────────────
        head("📅  Новые занятия в расписании")
        schedules_all = []

        res = await db.execute(select(Schedule))
        schedules_all = list(res.scalars().all())
        existing_keys = {(s.day_of_week, str(s.time_slot)[:5]) for s in schedules_all}

        for day, t_time, teacher_key, style, max_cap, loc in NEW_SCHEDULES:
            key = (day, t_time.strftime("%H:%M"))
            if key in existing_keys:
                info(f"Занятие {day} {key[1]} уже есть")
                continue
            teacher = teachers.get(teacher_key)
            if not teacher:
                info(f"Тренер {teacher_key} не найден, пропускаем")
                continue
            sc = Schedule(day_of_week=day, time_slot=t_time, teacher_id=teacher.id,
                          dance_style=style, max_capacity=max_cap, location=loc)
            db.add(sc); await db.flush()
            schedules_all.append(sc)
            ok(f"{day:12} {t_time.strftime('%H:%M')}  {style}")

        # ── 3. Ученики ────────────────────────────────────────────────────
        head("🧑‍🎓  30 учеников")
        students = []

        for fn, ln, email, phone, bdate in STUDENTS_DATA:
            login = email.split("@")[0].replace(".", "_")
            # Проверяем email
            res = await db.execute(select(Student).where(Student.email == email))
            if res.scalar_one_or_none():
                info(f"Ученик {email} уже есть")
                res2 = await db.execute(select(Student).where(Student.email == email))
                students.append(res2.scalar_one())
                continue
            u = await get_or_create_user(db, login, "student123", "student")
            s = Student(user_id=u.id, first_name=fn, last_name=ln,
                        email=email, phone=phone, birth_date=bdate)
            db.add(s); await db.flush()
            students.append(s)
            ok(f"{fn} {ln} <{email}>")

        # ── 4. Типы абонементов (уже есть, просто загружаем) ─────────────
        res = await db.execute(select(SubscriptionType))
        sub_types = list(res.scalars().all())
        head(f"🎫  Типов абонементов: {len(sub_types)}")
        for st in sub_types:
            info(f"  {st.name} — {st.price} руб.")

        # ── 5. Скидки ─────────────────────────────────────────────────────
        head("💸  Скидки")
        res = await db.execute(select(Discount))
        discounts = list(res.scalars().all())
        info(f"Скидок в БД: {len(discounts)}")

        # ── 6. Абонементы — продажи за 3 месяца ──────────────────────────
        head("📋  Продажи абонементов (3 месяца истории)")
        today = date.today()

        # Распределяем типы: разные ученики — разные абонементы
        type_weights = [0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 4, 5]  # индексы sub_types

        subs_created = 0
        for i, student in enumerate(students):
            # Проверяем, есть ли уже абонемент
            res = await db.execute(
                select(Subscription).where(Subscription.student_id == student.id)
            )
            if res.scalars().first():
                continue

            # Выбираем тип
            type_idx = type_weights[i % len(type_weights)]
            if type_idx >= len(sub_types):
                type_idx = 2
            st = sub_types[type_idx]

            # Дата начала — случайно в последние 3 месяца
            days_ago = random.randint(0, 90)
            start = today - timedelta(days=days_ago)
            end   = start + timedelta(days=st.validity_days)

            # Применяем скидку случайно (30% шанс)
            price = st.price
            if discounts and random.random() < 0.3:
                d = random.choice(discounts)
                price = round(price * (1 - d.discount_percent / Decimal("100")), 2)

            sub = Subscription(
                student_id=student.id,
                subscription_type_id=st.id,
                classes_left=st.total_classes,
                start_date=start,
                end_date=end,
                status="active" if end >= today else "expired",
                price_paid=price,
            )
            # Имитируем created_at в прошлом для аналитики
            db.add(sub)
            await db.flush()
            subs_created += 1

        ok(f"Создано абонементов: {subs_created}")

        # Добавляем продажи в предыдущие месяцы (для графика выручки)
        head("💰  Исторические продажи (прошлые месяцы)")
        hist_created = 0
        for student in students[:20]:  # первые 20 учеников
            for months_back in [1, 2, 3]:
                start = today.replace(day=1) - timedelta(days=months_back * 30)
                start = start.replace(day=random.randint(1, 28))
                st = sub_types[random.randint(1, min(3, len(sub_types)-1))]
                end = start + timedelta(days=st.validity_days)
                price = st.price * Decimal(str(round(random.uniform(0.8, 1.0), 2)))
                price = round(price, 2)

                sub = Subscription(
                    student_id=student.id,
                    subscription_type_id=st.id,
                    classes_left=0,
                    start_date=start,
                    end_date=end,
                    status="expired",
                    price_paid=price,
                )
                db.add(sub)
                hist_created += 1

        await db.flush()
        ok(f"Исторических продаж: {hist_created}")

        # ── 7. Записи на занятия ──────────────────────────────────────────
        head("✍️   Записи на занятия")
        enroll_created = 0

        for student in students:
            # Каждый ученик записывается на 2-4 случайных занятия
            n = random.randint(2, 4)
            chosen = random.sample(schedules_all, min(n, len(schedules_all)))
            for sc in chosen:
                res = await db.execute(
                    select(Enrollment).where(
                        Enrollment.student_id == student.id,
                        Enrollment.schedule_id == sc.id,
                        Enrollment.status == "active",
                    )
                )
                if res.scalar_one_or_none():
                    continue
                # Проверяем вместимость
                cnt_res = await db.execute(
                    select(func.count(Enrollment.id)).where(
                        Enrollment.schedule_id == sc.id,
                        Enrollment.status == "active",
                    )
                )
                if cnt_res.scalar_one() >= sc.max_capacity:
                    continue
                enr = Enrollment(student_id=student.id, schedule_id=sc.id, status="active")
                db.add(enr)
                enroll_created += 1

        await db.flush()
        ok(f"Записей на занятия: {enroll_created}")

        # ── 8. История посещений ──────────────────────────────────────────
        head("📊  История посещений (90 дней)")
        visits_created = 0

        # Загружаем все активные записи
        res = await db.execute(
            select(Enrollment).where(Enrollment.status == "active")
        )
        enrollments = list(res.scalars().all())

        # Загружаем активные абонементы
        subs_map = {}
        res = await db.execute(select(Subscription).where(Subscription.status.in_(["active","expired"])))
        for sub in res.scalars().all():
            if sub.student_id not in subs_map:
                subs_map[sub.student_id] = []
            subs_map[sub.student_id].append(sub)

        # Для каждой записи генерируем посещения за последние 12 недель
        for enr in enrollments:
            # Получаем расписание
            sc_res = await db.execute(select(Schedule).where(Schedule.id == enr.schedule_id))
            sc = sc_res.scalar_one_or_none()
            if not sc:
                continue

            # Находим все даты этого дня недели за последние 12 недель
            day_map = {
                "Monday":0,"Tuesday":1,"Wednesday":2,"Thursday":3,
                "Friday":4,"Saturday":5,"Sunday":6
            }
            target_weekday = day_map.get(sc.day_of_week, 0)
            visit_dates = []
            for weeks_back in range(12):
                d = today - timedelta(weeks=weeks_back)
                # Находим нужный день недели
                diff = (d.weekday() - target_weekday) % 7
                visit_d = d - timedelta(days=diff)
                if visit_d <= today and visit_d >= today - timedelta(days=90):
                    visit_dates.append(visit_d)

            # Ученик посещает ~75% занятий
            for vdate in visit_dates:
                if random.random() > 0.75:
                    continue

                # Проверяем дубликат
                dup = await db.execute(
                    select(Visit).where(
                        Visit.student_id == enr.student_id,
                        Visit.schedule_id == enr.schedule_id,
                        Visit.visit_date == vdate,
                    )
                )
                if dup.scalar_one_or_none():
                    continue

                # Статус посещения
                r = random.random()
                status = "present" if r < 0.85 else "late" if r < 0.95 else "absent"

                # Находим подходящий абонемент
                sub_id = None
                student_subs = subs_map.get(enr.student_id, [])
                for sub in student_subs:
                    if sub.start_date <= vdate <= sub.end_date:
                        sub_id = sub.id
                        break

                visit = Visit(
                    student_id=enr.student_id,
                    schedule_id=enr.schedule_id,
                    subscription_id=sub_id,
                    visit_date=vdate,
                    status=status,
                )
                db.add(visit)
                visits_created += 1

            # Сохраняем пачками
            if visits_created % 200 == 0 and visits_created > 0:
                await db.flush()

        await db.flush()
        ok(f"Посещений создано: {visits_created}")

        await db.commit()

    # ── Итог ──────────────────────────────────────────────────────────────
    print(f"\n{B}{G}{'─'*55}")
    print("  ✅  БД заполнена расширенными тестовыми данными!")
    print(f"{'─'*55}{R}")
    print(f"""
{B}Что добавлено:{R}
  • Преподавателей:    {len(NEW_TEACHERS)} новых
  • Учеников:         до 30
  • Занятий:          +{len(NEW_SCHEDULES)} новых
  • Абонементов:      ~{len(STUDENTS_DATA)} активных + ~{len(STUDENTS_DATA[:20])*3} исторических
  • Посещений:        ~{visits_created} за 90 дней

{B}Новые аккаунты преподавателей:{R}
  teacher_elena   / teacher123
  teacher_dmitry  / teacher123
""")


if __name__ == "__main__":
    asyncio.run(seed_rich())
