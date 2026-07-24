"""
Employee API routes — employees, shifts, and attendance
"""
from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.modules.auth.dependencies import get_current_user, get_current_admin
from app.modules.employee.enums import AttendanceStatus
from app.modules.employee.schema import (
    EmployeeCreate, EmployeeUpdate, EmployeeResponse,
    EmployeeShiftCreate, EmployeeShiftUpdate, EmployeeShiftResponse,
    AttendanceCreate, AttendanceUpdate, AttendanceResponse, AttendanceCheckIn, AttendanceCheckOut,
)
from app.modules.employee.service import (
    EmployeeService, EmployeeShiftService, AttendanceService,
)

router = APIRouter(tags=["employees"])


# ── Employees ──────────────────────────────────────────────────────────────────

@router.post("/api/employees", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(data: EmployeeCreate, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Create an employee (Admin only)"""
    return EmployeeService.create(data, db)


@router.get("/api/employees", response_model=list[EmployeeResponse])
def list_employees(_=Depends(get_current_user), db: Session = Depends(get_db)):
    """List all employees"""
    return EmployeeService.get_all(db)


@router.get("/api/employees/{employee_id}", response_model=EmployeeResponse)
def get_employee(employee_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """Get employee details by ID"""
    return EmployeeService.get_by_id(employee_id, db)


@router.put("/api/employees/{employee_id}", response_model=EmployeeResponse)
def update_employee(employee_id: UUID, data: EmployeeUpdate, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Update an employee (Admin only)"""
    return EmployeeService.update(employee_id, data, db)


@router.delete("/api/employees/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(employee_id: UUID, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Delete an employee (Admin only)"""
    EmployeeService.delete(employee_id, db)


# ── Employee Shifts ────────────────────────────────────────────────────────────

@router.post("/api/employees/{employee_id}/shifts", response_model=EmployeeShiftResponse, status_code=status.HTTP_201_CREATED)
def create_employee_shift(
    employee_id: UUID,
    data: EmployeeShiftCreate,
    _=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Assign a shift to an employee (Admin only)"""
    return EmployeeShiftService.create(employee_id, data, db)


@router.get("/api/employees/{employee_id}/shifts", response_model=list[EmployeeShiftResponse])
def list_employee_shifts(employee_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """List shifts assigned to an employee"""
    return EmployeeShiftService.get_by_employee(employee_id, db)


@router.put("/api/employees/{employee_id}/shifts/{shift_id}", response_model=EmployeeShiftResponse)
def update_employee_shift(
    employee_id: UUID,
    shift_id: UUID,
    data: EmployeeShiftUpdate,
    _=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update an employee shift (Admin only)"""
    return EmployeeShiftService.update(employee_id, shift_id, data, db)


@router.delete("/api/employees/{employee_id}/shifts/{shift_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee_shift(
    employee_id: UUID,
    shift_id: UUID,
    _=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete an employee shift (Admin only)"""
    EmployeeShiftService.delete(employee_id, shift_id, db)


# ── Attendance ────────────────────────────────────────────────────────────────

@router.post("/api/employees/{employee_id}/check-in", response_model=AttendanceResponse, status_code=status.HTTP_201_CREATED)
def check_in_employee(
    employee_id: UUID,
    data: AttendanceCheckIn,
    _=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Clock-in employee attendance"""
    return AttendanceService.check_in(employee_id, data, db)


@router.post("/api/employees/{employee_id}/check-out", response_model=AttendanceResponse)
def check_out_employee(
    employee_id: UUID,
    data: AttendanceCheckOut,
    _=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Clock-out employee attendance"""
    return AttendanceService.check_out(employee_id, data, db)


@router.post("/api/attendance", response_model=AttendanceResponse, status_code=status.HTTP_201_CREATED)
def create_attendance_record(
    data: AttendanceCreate,
    _=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Manually record an attendance entry (Admin only)"""
    return AttendanceService.create(data, db)


@router.get("/api/employees/{employee_id}/attendance", response_model=list[AttendanceResponse])
def get_employee_attendance(
    employee_id: UUID,
    status_filter: Optional[AttendanceStatus] = Query(default=None, alias="status"),
    _=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get attendance records for an employee"""
    return AttendanceService.get_by_employee(employee_id, db, status_filter=status_filter)


@router.put("/api/attendance/{attendance_id}", response_model=AttendanceResponse)
def update_attendance_record(
    attendance_id: UUID,
    data: AttendanceUpdate,
    _=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update an attendance record (Admin only)"""
    return AttendanceService.update(attendance_id, data, db)
