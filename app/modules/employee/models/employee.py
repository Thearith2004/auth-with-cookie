"""
Employee database model
"""
import uuid
from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Numeric, UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class Employee(Base):
    """Employee model"""
    __tablename__ = "employees"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    employee_code = Column(String(50), unique=True, index=True, nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone = Column(String(50), nullable=True)
    position = Column(String(100), nullable=True)
    hire_date = Column(DateTime, nullable=True)
    salary = Column(Numeric(10, 2), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    user = relationship("User")
    shifts = relationship("EmployeeShift", back_populates="employee", cascade="all, delete-orphan")
    attendances = relationship("Attendance", back_populates="employee", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Employee(id={self.id}, code={self.employee_code}, name={self.first_name} {self.last_name})>"
