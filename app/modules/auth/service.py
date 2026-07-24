"""
Auth service — business logic (replaces AuthController)
"""
from uuid import UUID
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.modules.auth.models import User, Permission, RolePermission
from app.modules.auth.enums import UserRole
from app.modules.auth.schema import (
    UserLogin,
    UserUpdate,
    ChangePassword,
    UpdateProfile,
    ForgotPassword,
    VerifyOTP,
    ResetPassword,
    PermissionCreate,
    RolePermissionAssign,
)
from app.core.security import get_password_hash, verify_password, otp_manager


class AuthService:
    """Handle authentication operations"""

    @staticmethod
    def authenticate_user(login_data: UserLogin, db: Session) -> User:
        """Authenticate user by email and password"""
        user = db.query(User).filter(User.email == login_data.email).first()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        if not verify_password(login_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )

        return user

    @staticmethod
    def update_user(user: User, update_data: UserUpdate, db: Session) -> User:
        """Update user details"""
        if update_data.email is not None:
            existing = db.query(User).filter(
                User.email == update_data.email,
                User.id != user.id
            ).first()
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already in use"
                )
            user.email = update_data.email

        if update_data.full_name is not None:
            user.full_name = update_data.full_name

        if update_data.password is not None:
            user.hashed_password = get_password_hash(update_data.password)

        if update_data.role is not None:
            user.role = update_data.role

        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def change_password(user: User, data: ChangePassword, db: Session):
        """Change user password after verifying current password"""
        if not verify_password(data.current_password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Incorrect current password"
            )

        if verify_password(data.new_password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="New password cannot be the same as current password"
            )

        user.hashed_password = get_password_hash(data.new_password)
        db.commit()

    @staticmethod
    def update_profile(user: User, data: UpdateProfile, db: Session) -> User:
        """Update user's email and/or full name"""
        if data.email is not None and data.email != user.email:
            existing = db.query(User).filter(
                User.email == data.email,
                User.id != user.id
            ).first()
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already in use"
                )
            user.email = data.email

        if data.full_name is not None:
            user.full_name = data.full_name

        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def forgot_password(data: ForgotPassword, db: Session) -> None:
        """Generate and send an OTP to the user's email."""
        user = db.query(User).filter(User.email == data.email).first()
        if user and user.is_active:
            otp_manager.generate_otp(data.email)

    @staticmethod
    def verify_otp(data: VerifyOTP) -> None:
        """Verify the 6-digit OTP for password reset."""
        if not otp_manager.verify_otp(data.email, data.otp):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired OTP"
            )

    @staticmethod
    def reset_password(data: ResetPassword, db: Session) -> None:
        """Reset password after OTP has been verified."""
        if not otp_manager.is_verified(data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="OTP not verified. Please verify your OTP first."
            )

        if not otp_manager.verify_otp(data.email, data.otp):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired OTP"
            )

        user = db.query(User).filter(User.email == data.email).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        user.hashed_password = get_password_hash(data.new_password)
        db.commit()
        otp_manager.clear(data.email)


# ── PermissionService ──────────────────────────────────────────────────────────

class PermissionService:

    @staticmethod
    def create(data: PermissionCreate, db: Session) -> Permission:
        if db.query(Permission).filter(Permission.name == data.name).first():
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Permission name already exists")
        perm = Permission(**data.model_dump())
        db.add(perm)
        db.commit()
        db.refresh(perm)
        return perm

    @staticmethod
    def get_all(db: Session) -> list[Permission]:
        return db.query(Permission).all()

    @staticmethod
    def delete(permission_id: UUID, db: Session) -> None:
        perm = db.query(Permission).filter(Permission.id == permission_id).first()
        if not perm:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Permission not found")
        db.delete(perm)
        db.commit()


# ── RolePermissionService ──────────────────────────────────────────────────────

class RolePermissionService:

    @staticmethod
    def assign_permissions(role: UserRole, data: RolePermissionAssign, db: Session) -> list[RolePermission]:
        assigned = []
        for perm_id in data.permission_ids:
            perm = db.query(Permission).filter(Permission.id == perm_id).first()
            if not perm:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"Permission ID {perm_id} not found")

            existing = db.query(RolePermission).filter(
                RolePermission.role == role,
                RolePermission.permission_id == perm_id
            ).first()

            if not existing:
                rp = RolePermission(role=role, permission_id=perm_id)
                db.add(rp)
                assigned.append(rp)

        db.commit()
        for rp in assigned:
            db.refresh(rp)

        return RolePermissionService.get_role_permissions(role, db)

    @staticmethod
    def get_role_permissions(role: UserRole, db: Session) -> list[RolePermission]:
        return db.query(RolePermission).filter(RolePermission.role == role).all()

    @staticmethod
    def revoke_permission(role: UserRole, permission_id: UUID, db: Session) -> None:
        rp = db.query(RolePermission).filter(
            RolePermission.role == role,
            RolePermission.permission_id == permission_id
        ).first()
        if not rp:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Role permission mapping not found")
        db.delete(rp)
        db.commit()

    @staticmethod
    def user_has_permission(user_role: UserRole, permission_name: str, db: Session) -> bool:
        """Check if user role has a specific permission name"""
        rp = db.query(RolePermission).join(Permission).filter(
            RolePermission.role == user_role,
            Permission.name == permission_name
        ).first()
        return rp is not None

