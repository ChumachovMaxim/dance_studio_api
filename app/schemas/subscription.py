from pydantic import BaseModel, field_validator
from typing import Optional, Literal
from datetime import date
from decimal import Decimal


class SubscriptionTypeCreate(BaseModel):
    name: str
    total_classes: Optional[int] = None   # None = безлимит
    validity_days: int
    price: Decimal


class SubscriptionTypeOut(BaseModel):
    id: int
    name: str
    total_classes: Optional[int]
    validity_days: int
    price: Decimal

    model_config = {"from_attributes": True}


class SubscriptionSell(BaseModel):
    """Продажа абонемента ученику (используется администратором)."""
    student_id: int
    subscription_type_id: int
    start_date: date
    discount_id: Optional[int] = None   # применить скидку


class SubscriptionOut(BaseModel):
    id: int
    student_id: int
    subscription_type_id: int
    classes_left: Optional[int]
    start_date: date
    end_date: date
    status: str
    price_paid: Decimal

    model_config = {"from_attributes": True}


class SubscriptionStatusUpdate(BaseModel):
    status: Literal["active", "expired", "blocked"]
