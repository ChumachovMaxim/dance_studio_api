from pydantic import BaseModel, field_validator
from typing import Optional, Literal
from datetime import date
from decimal import Decimal


class DiscountCreate(BaseModel):
    name: str
    description: Optional[str] = None
    discount_percent: Decimal
    valid_from: date
    valid_until: date
    applies_to: Literal["all", "students", "new_users"] = "all"

    @field_validator("discount_percent")
    @classmethod
    def valid_percent(cls, v: Decimal) -> Decimal:
        if not (0 <= v <= 100):
            raise ValueError("discount_percent must be between 0 and 100")
        return v

    @field_validator("valid_until")
    @classmethod
    def end_after_start(cls, v: date, info) -> date:
        if "valid_from" in info.data and v < info.data["valid_from"]:
            raise ValueError("valid_until must be >= valid_from")
        return v


class DiscountOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    discount_percent: Decimal
    valid_from: date
    valid_until: date
    applies_to: str

    model_config = {"from_attributes": True}
