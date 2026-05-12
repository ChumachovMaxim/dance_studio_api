from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from app.core.database import Base


class Studio(Base):
    __tablename__ = "studios"

    id = Column(Integer, primary_key=True, index=True)
    address = Column(String(255), nullable=False)
    phone = Column(String(20))
    social_media = Column(JSONB)
    capacity = Column(Integer)
    description = Column(Text)
