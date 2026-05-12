from sqlalchemy import Column, Integer, String, Time, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class Schedule(Base):
    __tablename__ = "schedules"

    id = Column(Integer, primary_key=True, index=True)
    day_of_week = Column(String(10), nullable=False)
    time_slot = Column(Time, nullable=False)
    teacher_id = Column(Integer, ForeignKey("teachers.id", ondelete="SET NULL"), nullable=True)
    dance_style = Column(String(50), nullable=False)
    max_capacity = Column(Integer, nullable=False)
    location = Column(String(100))

    # Relationships
    teacher = relationship("Teacher", back_populates="schedules")
    enrollments = relationship("Enrollment", back_populates="schedule", cascade="all, delete-orphan")
    visits = relationship("Visit", back_populates="schedule")
