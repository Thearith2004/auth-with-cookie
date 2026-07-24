"""
EmployeeShift database model
"""
import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class EmployeeShift(Base):
    """Employee shift model"""
    __tablename__ = "employee_shifts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="CASCADE"), nullable=False)
    shift_name = Column(String(100), nullable=False)
    shift_date = Column(DateTime, nullable=False)
    start_time = Column(String(10), nullable=False)  # e.g. "08:00"
    end_time = Column(String(10), nullable=False)    # e.g. "17:00"
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    employee = relationship("Employee", back_populates="shifts")
    attendances = relationship("Attendance", back_populates="shift")

    def __repr__(self):
        return f"<EmployeeShift(id={self.id}, employee_id={self.employee_id}, date={self.shift_date})>"
