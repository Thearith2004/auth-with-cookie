"""
Attendance database model
"""
import uuid
from sqlalchemy import Column, DateTime, ForeignKey, Enum as SQLEnum, Text, UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base
from app.modules.employee.enums import AttendanceStatus


class Attendance(Base):
    """Attendance clock-in / clock-out model"""
    __tablename__ = "attendance"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id", ondelete="CASCADE"), nullable=False)
    shift_id = Column(UUID(as_uuid=True), ForeignKey("employee_shifts.id", ondelete="SET NULL"), nullable=True)
    date = Column(DateTime, default=datetime.utcnow, nullable=False)
    check_in = Column(DateTime, nullable=True)
    check_out = Column(DateTime, nullable=True)
    status = Column(
        SQLEnum(AttendanceStatus, values_callable=lambda x: [e.value for e in x], native_enum=False, length=50),
        default=AttendanceStatus.PRESENT,
        nullable=False
    )
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    employee = relationship("Employee", back_populates="attendances")
    shift = relationship("EmployeeShift", back_populates="attendances")

    def __repr__(self):
        return f"<Attendance(id={self.id}, employee_id={self.employee_id}, status={self.status})>"
