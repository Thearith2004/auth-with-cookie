"""
Employee, Shift & Attendance Seeder
"""
from datetime import datetime, timedelta
from decimal import Decimal
from sqlalchemy.orm import Session
from app.modules.employee.models import Employee, EmployeeShift, Attendance
from app.modules.employee.enums import AttendanceStatus
from app.modules.auth.models import User


class EmployeeSeeder:
    @staticmethod
    def run(db: Session):
        print("  ▶ Seeding Employees, Shifts & Attendance...")

        staff_user = db.query(User).filter(User.email == "employee@gmail.com").first()

        employees_data = [
            {
                "employee_code": "EMP-001",
                "first_name": "John",
                "last_name": "Staff",
                "phone": "+1-555-0301",
                "position": "Store Manager",
                "salary": Decimal("4500.00"),
                "user_id": staff_user.id if staff_user else None,
            },
            {
                "employee_code": "EMP-002",
                "first_name": "Sarah",
                "last_name": "Connor",
                "phone": "+1-555-0302",
                "position": "Cashier",
                "salary": Decimal("3200.00"),
                "user_id": None,
            }
        ]

        created_employees = []
        for e_data in employees_data:
            emp = db.query(Employee).filter(Employee.employee_code == e_data["employee_code"]).first()
            if not emp:
                emp = Employee(**e_data)
                db.add(emp)
                db.commit()
                db.refresh(emp)
            created_employees.append(emp)

        # Seed sample Shift & Attendance for today
        now = datetime.utcnow()
        today = now.replace(hour=0, minute=0, second=0, microsecond=0)

        for emp in created_employees:
            shift = db.query(EmployeeShift).filter(
                EmployeeShift.employee_id == emp.id,
                EmployeeShift.shift_date == today
            ).first()

            if not shift:
                shift = EmployeeShift(
                    employee_id=emp.id,
                    shift_name="Morning Shift",
                    shift_date=today,
                    start_time="08:00",
                    end_time="17:00"
                )
                db.add(shift)
                db.commit()
                db.refresh(shift)

            attendance = db.query(Attendance).filter(
                Attendance.employee_id == emp.id,
                Attendance.shift_id == shift.id
            ).first()

            if not attendance:
                check_in_time = today + timedelta(hours=8, minutes=5)
                check_out_time = today + timedelta(hours=17, minutes=0)
                attendance = Attendance(
                    employee_id=emp.id,
                    shift_id=shift.id,
                    date=today,
                    check_in=check_in_time,
                    check_out=check_out_time,
                    status=AttendanceStatus.PRESENT,
                    notes="Punctual attendance"
                )
                db.add(attendance)

        db.commit()
        print("    ✓ Employees, Shifts & Attendance seeded successfully")
