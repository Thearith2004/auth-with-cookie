"""
Employee service — business logic for employees, shifts, and attendance
"""
from datetime import datetime
from typing import Optional
from uuid import UUID
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.modules.employee.models import Employee, EmployeeShift, Attendance
from app.modules.employee.enums import AttendanceStatus
from app.modules.employee.schema import (
    EmployeeCreate, EmployeeUpdate,
    EmployeeShiftCreate, EmployeeShiftUpdate,
    AttendanceCreate, AttendanceUpdate, AttendanceCheckIn, AttendanceCheckOut
)


# ── EmployeeService ────────────────────────────────────────────────────────────

class EmployeeService:

    @staticmethod
    def create(data: EmployeeCreate, db: Session) -> Employee:
        if db.query(Employee).filter(Employee.employee_code == data.employee_code).first():
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Employee code already exists")
        employee = Employee(**data.model_dump())
        db.add(employee)
        db.commit()
        db.refresh(employee)
        return employee

    @staticmethod
    def get_all(db: Session) -> list[Employee]:
        return db.query(Employee).all()

    @staticmethod
    def get_by_id(employee_id: UUID, db: Session) -> Employee:
        employee = db.query(Employee).filter(Employee.id == employee_id).first()
        if not employee:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Employee not found")
        return employee

    @staticmethod
    def update(employee_id: UUID, data: EmployeeUpdate, db: Session) -> Employee:
        employee = EmployeeService.get_by_id(employee_id, db)
        if data.employee_code is not None and data.employee_code != employee.employee_code:
            if db.query(Employee).filter(Employee.employee_code == data.employee_code, Employee.id != employee_id).first():
                raise HTTPException(status.HTTP_400_BAD_REQUEST, "Employee code already exists")
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(employee, field, value)
        db.commit()
        db.refresh(employee)
        return employee

    @staticmethod
    def delete(employee_id: UUID, db: Session) -> None:
        employee = EmployeeService.get_by_id(employee_id, db)
        db.delete(employee)
        db.commit()


# ── EmployeeShiftService ───────────────────────────────────────────────────────

class EmployeeShiftService:

    @staticmethod
    def create(employee_id: UUID, data: EmployeeShiftCreate, db: Session) -> EmployeeShift:
        EmployeeService.get_by_id(employee_id, db)
        shift = EmployeeShift(employee_id=employee_id, **data.model_dump())
        db.add(shift)
        db.commit()
        db.refresh(shift)
        return shift

    @staticmethod
    def get_by_employee(employee_id: UUID, db: Session) -> list[EmployeeShift]:
        EmployeeService.get_by_id(employee_id, db)
        return db.query(EmployeeShift).filter(
            EmployeeShift.employee_id == employee_id
        ).order_by(EmployeeShift.shift_date.desc()).all()

    @staticmethod
    def get_by_id(employee_id: UUID, shift_id: UUID, db: Session) -> EmployeeShift:
        shift = db.query(EmployeeShift).filter(
            EmployeeShift.id == shift_id,
            EmployeeShift.employee_id == employee_id
        ).first()
        if not shift:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Shift not found")
        return shift

    @staticmethod
    def update(employee_id: UUID, shift_id: UUID, data: EmployeeShiftUpdate, db: Session) -> EmployeeShift:
        shift = EmployeeShiftService.get_by_id(employee_id, shift_id, db)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(shift, field, value)
        db.commit()
        db.refresh(shift)
        return shift

    @staticmethod
    def delete(employee_id: UUID, shift_id: UUID, db: Session) -> None:
        shift = EmployeeShiftService.get_by_id(employee_id, shift_id, db)
        db.delete(shift)
        db.commit()


# ── AttendanceService ─────────────────────────────────────────────────────────

class AttendanceService:

    @staticmethod
    def check_in(employee_id: UUID, data: AttendanceCheckIn, db: Session) -> Attendance:
        EmployeeService.get_by_id(employee_id, db)
        now = datetime.utcnow()

        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        existing = db.query(Attendance).filter(
            Attendance.employee_id == employee_id,
            Attendance.date >= today_start,
            Attendance.check_out.is_(None)
        ).first()

        if existing:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Employee has already checked in and not checked out yet")

        attendance = Attendance(
            employee_id=employee_id,
            shift_id=data.shift_id,
            date=now,
            check_in=now,
            status=AttendanceStatus.PRESENT,
            notes=data.notes
        )
        db.add(attendance)
        db.commit()
        db.refresh(attendance)
        return attendance

    @staticmethod
    def check_out(employee_id: UUID, data: AttendanceCheckOut, db: Session) -> Attendance:
        EmployeeService.get_by_id(employee_id, db)
        now = datetime.utcnow()

        attendance = db.query(Attendance).filter(
            Attendance.employee_id == employee_id,
            Attendance.check_out.is_(None)
        ).order_by(Attendance.check_in.desc()).first()

        if not attendance:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "No active check-in record found for this employee")

        attendance.check_out = now
        if data.notes:
            attendance.notes = (attendance.notes + " | " if attendance.notes else "") + data.notes

        db.commit()
        db.refresh(attendance)
        return attendance

    @staticmethod
    def create(data: AttendanceCreate, db: Session) -> Attendance:
        EmployeeService.get_by_id(data.employee_id, db)
        attendance = Attendance(**data.model_dump())
        db.add(attendance)
        db.commit()
        db.refresh(attendance)
        return attendance

    @staticmethod
    def get_by_employee(
        employee_id: UUID,
        db: Session,
        status_filter: Optional[AttendanceStatus] = None
    ) -> list[Attendance]:
        EmployeeService.get_by_id(employee_id, db)
        query = db.query(Attendance).filter(Attendance.employee_id == employee_id)
        if status_filter:
            query = query.filter(Attendance.status == status_filter)
        return query.order_by(Attendance.date.desc()).all()

    @staticmethod
    def update(attendance_id: UUID, data: AttendanceUpdate, db: Session) -> Attendance:
        attendance = db.query(Attendance).filter(Attendance.id == attendance_id).first()
        if not attendance:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Attendance record not found")

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(attendance, field, value)
        db.commit()
        db.refresh(attendance)
        return attendance
