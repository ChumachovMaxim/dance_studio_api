from sqlalchemy import Column, Integer, DateTime, ForeignKey, String, func, Date
from sqlalchemy.orm import relationship
from app.core.database import Base


class Visit(Base):
    """Факт посещения занятия — создаётся при отметке посещаемости."""
    __tablename__ = "visits"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    schedule_id = Column(Integer, ForeignKey("schedules.id", ondelete="CASCADE"), nullable=False)
    subscription_id = Column(Integer, ForeignKey("subscriptions.id", ondelete="SET NULL"), nullable=True)
    visit_date = Column(Date, nullable=False)
    marked_at = Column(DateTime, server_default=func.now())
    status = Column(String(20), default="present")  # present | absent | late

    # Relationships
    student = relationship("Student", back_populates="visits")
    schedule = relationship("Schedule", back_populates="visits")
    subscription = relationship("Subscription", back_populates="visits")
