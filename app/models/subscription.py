from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, func, Numeric
from sqlalchemy.orm import relationship
from app.core.database import Base


class SubscriptionType(Base):
    """Справочник типов абонементов."""
    __tablename__ = "subscription_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)          # "8 занятий", "Безлимит"
    total_classes = Column(Integer, nullable=True)       # None = безлимит
    validity_days = Column(Integer, nullable=False)      # срок действия в днях
    price = Column(Numeric(10, 2), nullable=False)

    subscriptions = relationship("Subscription", back_populates="subscription_type")


class Subscription(Base):
    """Абонемент конкретного ученика."""
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    subscription_type_id = Column(Integer, ForeignKey("subscription_types.id"), nullable=False)
    classes_left = Column(Integer, nullable=True)        # None = безлимит
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    status = Column(String(20), default="active")        # active | expired | blocked
    price_paid = Column(Numeric(10, 2), nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    student = relationship("Student", back_populates="subscriptions")
    subscription_type = relationship("SubscriptionType", back_populates="subscriptions")
    visits = relationship("Visit", back_populates="subscription")
