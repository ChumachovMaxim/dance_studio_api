from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
from datetime import date, timedelta
from decimal import Decimal
from fastapi import HTTPException
from app.models.subscription import Subscription, SubscriptionType
from app.models.discount import Discount
from app.schemas.subscription import SubscriptionTypeCreate, SubscriptionSell


class SubscriptionService:

    # ── Типы абонементов ──────────────────────────────────────────────────────

    @staticmethod
    async def create_type(db: AsyncSession, data: SubscriptionTypeCreate) -> SubscriptionType:
        obj = SubscriptionType(**data.model_dump())
        db.add(obj)
        await db.flush()
        return obj

    @staticmethod
    async def list_types(db: AsyncSession) -> list[SubscriptionType]:
        result = await db.execute(select(SubscriptionType))
        return list(result.scalars().all())

    @staticmethod
    async def get_type(db: AsyncSession, type_id: int) -> SubscriptionType:
        result = await db.execute(select(SubscriptionType).where(SubscriptionType.id == type_id))
        obj = result.scalar_one_or_none()
        if not obj:
            raise HTTPException(status_code=404, detail="Subscription type not found")
        return obj

    # ── Продажа абонемента ────────────────────────────────────────────────────

    @staticmethod
    async def sell(db: AsyncSession, data: SubscriptionSell) -> Subscription:
        sub_type = await SubscriptionService.get_type(db, data.subscription_type_id)

        price = sub_type.price
        if data.discount_id:
            discount = await db.execute(
                select(Discount).where(Discount.id == data.discount_id)
            )
            discount_obj = discount.scalar_one_or_none()
            if discount_obj and discount_obj.valid_from <= data.start_date <= discount_obj.valid_until:
                price = price * (1 - discount_obj.discount_percent / Decimal("100"))

        end_date = data.start_date + timedelta(days=sub_type.validity_days)

        subscription = Subscription(
            student_id=data.student_id,
            subscription_type_id=data.subscription_type_id,
            classes_left=sub_type.total_classes,  # None для безлимита
            start_date=data.start_date,
            end_date=end_date,
            status="active",
            price_paid=round(price, 2),
        )
        db.add(subscription)
        await db.flush()
        return subscription

    # ── Получение активного абонемента ученика ────────────────────────────────

    @staticmethod
    async def get_active_subscription(db: AsyncSession, student_id: int) -> Optional[Subscription]:
        today = date.today()
        result = await db.execute(
            select(Subscription).where(
                Subscription.student_id == student_id,
                Subscription.status == "active",
                Subscription.start_date <= today,
                Subscription.end_date >= today,
            ).order_by(Subscription.end_date)
        )
        return result.scalars().first()

    @staticmethod
    async def list_by_student(db: AsyncSession, student_id: int) -> list[Subscription]:
        result = await db.execute(
            select(Subscription)
            .where(Subscription.student_id == student_id)
            .order_by(Subscription.created_at.desc())
        )
        return list(result.scalars().all())

    # ── Списание занятия ──────────────────────────────────────────────────────

    @staticmethod
    async def deduct_class(db: AsyncSession, subscription: Subscription) -> None:
        """Списывает одно занятие. Вызывается при отметке посещаемости."""
        today = date.today()

        if subscription.status != "active":
            raise HTTPException(status_code=400, detail="Subscription is not active")
        if subscription.end_date < today:
            subscription.status = "expired"
            raise HTTPException(status_code=400, detail="Subscription has expired")

        # Безлимитный абонемент — не списываем
        if subscription.classes_left is None:
            return

        if subscription.classes_left <= 0:
            subscription.status = "blocked"
            raise HTTPException(status_code=400, detail="No classes left on subscription")

        subscription.classes_left -= 1
        if subscription.classes_left == 0:
            subscription.status = "blocked"

    # ── Блокировка / разблокировка ────────────────────────────────────────────

    @staticmethod
    async def update_status(db: AsyncSession, subscription_id: int, new_status: str) -> Subscription:
        result = await db.execute(select(Subscription).where(Subscription.id == subscription_id))
        sub = result.scalar_one_or_none()
        if not sub:
            raise HTTPException(status_code=404, detail="Subscription not found")
        sub.status = new_status
        await db.flush()
        return sub
