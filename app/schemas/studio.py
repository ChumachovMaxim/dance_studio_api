from pydantic import BaseModel
from typing import Optional, Any


class StudioCreate(BaseModel):
    address: str
    phone: Optional[str] = None
    social_media: Optional[dict] = None
    capacity: Optional[int] = None
    description: Optional[str] = None


class StudioUpdate(BaseModel):
    address: Optional[str] = None
    phone: Optional[str] = None
    social_media: Optional[dict] = None
    capacity: Optional[int] = None
    description: Optional[str] = None


class StudioOut(BaseModel):
    id: int
    address: str
    phone: Optional[str]
    social_media: Optional[Any]
    capacity: Optional[int]
    description: Optional[str]

    model_config = {"from_attributes": True}
