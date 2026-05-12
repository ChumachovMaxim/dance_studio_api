from sqlalchemy import Column, Integer, String, Text, Date, Numeric
from app.core.database import Base


class Discount(Base):
    __tablename__ = "discounts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    discount_percent = Column(Numeric(5, 2), nullable=False)
    valid_from = Column(Date, nullable=False)
    valid_until = Column(Date, nullable=False)
    applies_to = Column(String(50), default="all")  # all | students | new_users
