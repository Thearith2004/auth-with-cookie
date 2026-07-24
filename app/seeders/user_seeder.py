"""
User & Permission Seeder
"""
from sqlalchemy.orm import Session
from app.modules.auth.models import User, Permission, RolePermission
from app.modules.auth.enums import UserRole
from app.core.security import get_password_hash


class UserSeeder:
    @staticmethod
    def run(db: Session):
        print("  ▶ Seeding Users & Permissions...")

        # 1. Admin User
        admin = db.query(User).filter(User.email == "admin@gmail.com").first()
        if not admin:
            admin = User(
                email="admin@gmail.com",
                hashed_password=get_password_hash("Password123!"),
                full_name="Administrator",
                is_active=True,
                role=UserRole.ADMIN
            )
            db.add(admin)
            db.commit()

        # 2. Staff User
        staff = db.query(User).filter(User.email == "employee@gmail.com").first()
        if not staff:
            staff = User(
                email="employee@gmail.com",
                hashed_password=get_password_hash("Password123!"),
                full_name="John Staff",
                is_active=True,
                role=UserRole.EMPLOYEE
            )
            db.add(staff)
            db.commit()

        # 3. Permissions
        permissions_data = [
            ("products:read", "View products and categories"),
            ("products:write", "Manage products and categories"),
            ("inventory:read", "View stock levels and movements"),
            ("inventory:write", "Perform stock adjustments and transfers"),
            ("suppliers:read", "View suppliers and contacts"),
            ("suppliers:write", "Manage suppliers and contacts"),
            ("employees:read", "View employees and attendance"),
            ("employees:write", "Manage employees, shifts, and attendance"),
        ]

        created_perms = {}
        for name, desc in permissions_data:
            perm = db.query(Permission).filter(Permission.name == name).first()
            if not perm:
                perm = Permission(name=name, description=desc)
                db.add(perm)
                db.commit()
                db.refresh(perm)
            created_perms[name] = perm.id

        # 4. Role Permissions (Employee read permissions)
        employee_perms = ["products:read", "inventory:read", "suppliers:read", "employees:read"]
        for perm_name in employee_perms:
            perm_id = created_perms[perm_name]
            rp = db.query(RolePermission).filter(
                RolePermission.role == UserRole.EMPLOYEE,
                RolePermission.permission_id == perm_id
            ).first()
            if not rp:
                rp = RolePermission(role=UserRole.EMPLOYEE, permission_id=perm_id)
                db.add(rp)
        db.commit()

        print("    ✓ Users & Permissions seeded successfully")
