"""
Employee Pydantic schemas
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field
from app.modules.employee.enums import AttendanceStatus


# ── Employee Schemas ──────────────────────────────────────────────────────────

class EmployeeBase(BaseModel):
    employee_code: str = Field(min_length=1, max_length=50)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    user_id: Optional[UUID] = None
    phone: Optional[str] = Field(default=None, max_length=50)
    position: Optional[str] = Field(default=None, max_length=100)
    hire_date: Optional[datetime] = None
    salary: Optional[Decimal] = Field(default=None, ge=0)
    is_active: Optional[bool] = True


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    employee_code: Optional[str] = Field(default=None, min_length=1, max_length=50)
    first_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    user_id: Optional[UUID] = None
    phone: Optional[str] = Field(default=None, max_length=50)
    position: Optional[str] = Field(default=None, max_length=100)
    hire_date: Optional[datetime] = None
    salary: Optional[Decimal] = Field(default=None, ge=0)
    is_active: Optional[bool] = None


class EmployeeResponse(BaseModel):
    id: UUID
    user_id: Optional[UUID] = None
    employee_code: str
    first_name: str
    last_name: str
    phone: Optional[str] = None
    position: Optional[str] = None
    hire_date: Optional[datetime] = None
    salary: Optional[Decimal] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ── EmployeeShift Schemas ──────────────────────────────────────────────────────

class EmployeeShiftCreate(BaseModel):
    shift_name: str = Field(min_length=1, max_length=100)
    shift_date: datetime
    start_time: str = Field(pattern=r"^\d{2}:\d{2}$")  # e.g. "08:00"
    end_time: str = Field(pattern=r"^\d{2}:\d{2}$")    # e.g. "17:00"


class EmployeeShiftUpdate(BaseModel):
    shift_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    shift_date: Optional[datetime] = None
    start_time: Optional[str] = Field(default=None, pattern=r"^\d{2}:\d{2}$")
    end_time: Optional[str] = Field(default=None, pattern=r"^\d{2}:\d{2}$")


class EmployeeShiftResponse(BaseModel):
    id: UUID
    employee_id: UUID
    shift_name: str
    shift_date: datetime
    start_time: str
    end_time: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ── Attendance Schemas ────────────────────────────────────────────────────────

class AttendanceCheckIn(BaseModel):
    shift_id: Optional[UUID] = None
    notes: Optional[str] = None


class AttendanceCheckOut(BaseModel):
    notes: Optional[str] = None


class AttendanceCreate(BaseModel):
    employee_id: UUID
    shift_id: Optional[UUID] = None
    date: datetime
    check_in: Optional[datetime] = None
    check_out: Optional[datetime] = None
    status: Optional[AttendanceStatus] = AttendanceStatus.PRESENT
    notes: Optional[str] = None


class AttendanceUpdate(BaseModel):
    check_in: Optional[datetime] = None
    check_out: Optional[datetime] = None
    status: Optional[AttendanceStatus] = None
    notes: Optional[str] = None


class AttendanceResponse(BaseModel):
    id: UUID
    employee_id: UUID
    shift_id: Optional[UUID] = None
    date: datetime
    check_in: Optional[datetime] = None
    check_out: Optional[datetime] = None
    status: AttendanceStatus
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
