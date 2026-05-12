"""Публичные эндпоинты — расписание и типы абонементов без авторизации."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.schedule_service import ScheduleService
from app.services.subscription_service import SubscriptionService
from app.schemas.subscription import SubscriptionTypeOut

router = APIRouter(prefix="/api/public", tags=["Public"])


@router.get("/schedules", summary="Расписание занятий (публичное)")
async def public_schedules(db: AsyncSession = Depends(get_db)):
    return await ScheduleService.list_all(db)


@router.get(
    "/subscription-types",
    response_model=list[SubscriptionTypeOut],
    summary="Типы абонементов (публичное)",
)
async def public_subscription_types(db: AsyncSession = Depends(get_db)):
    return await SubscriptionService.list_types(db)
