from sqlalchemy import Column, Integer, DateTime, ForeignKey, String, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Enrollment(Base):
    __tablename__ = "enrollments"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    schedule_id = Column(Integer, ForeignKey("schedules.id", ondelete="CASCADE"), nullable=False)
    enrollment_date = Column(DateTime, server_default=func.now())
    status = Column(String(20), default="active")  # active | canceled

    # Relationships
    student = relationship("Student", back_populates="enrollments")
    schedule = relationship("Schedule", back_populates="enrollments")
