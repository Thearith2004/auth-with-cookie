"""
Auth routes
"""
from uuid import UUID
from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import session_manager
from app.core.config import settings
from app.modules.auth.schema import (
    UserLogin,
    UserResponse,
    LoginResponse,
    ChangePassword,
    UpdateProfile,
    ForgotPassword,
    VerifyOTP,
    ResetPassword,
    PermissionCreate,
    PermissionResponse,
    RolePermissionAssign,
    RolePermissionResponse,
)
from app.modules.auth.models import User
from app.modules.auth.enums import UserRole
from app.modules.auth.service import AuthService, PermissionService, RolePermissionService
from app.modules.auth.dependencies import get_current_user, get_current_admin

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
def login(
    login_data: UserLogin,
    response: Response,
    db: Session = Depends(get_db)
):
    """Authenticate user and create session cookie"""
    user = AuthService.authenticate_user(login_data, db)

    session_token = session_manager.create_session_token(user.id)

    response.set_cookie(
        key=settings.session_cookie_name,
        value=session_token,
        max_age=settings.session_cookie_max_age,
        secure=settings.session_cookie_secure,
        httponly=settings.session_cookie_httponly,
        samesite=settings.session_cookie_samesite,
        path="/"
    )

    return {
        "message": "Login successful",
        "user": UserResponse.from_orm(user)
    }


@router.post("/logout")
def logout(response: Response):
    """Logout user and clear cookie"""
    response.delete_cookie(key=settings.session_cookie_name, path="/")
    return {"message": "Logout successful"}


@router.get("/me", response_model=UserResponse)
def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """Get authenticated user information"""
    return UserResponse.from_orm(current_user)


@router.put("/profile", response_model=UserResponse)
def update_profile(
    data: UpdateProfile,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user's email and/or full name"""
    updated = AuthService.update_profile(current_user, data, db)
    return UserResponse.from_orm(updated)


@router.put("/change-password")
def change_password(
    data: ChangePassword,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Change password — requires current password for verification"""
    AuthService.change_password(current_user, data, db)
    return {"message": "Password changed successfully"}


@router.post("/forgot-password")
def forgot_password(
    data: ForgotPassword,
    db: Session = Depends(get_db)
):
    """Request a 6-digit OTP for password reset."""
    AuthService.forgot_password(data, db)
    return {"message": "If that email is registered, an OTP has been sent."}


@router.post("/verify-otp")
def verify_otp(data: VerifyOTP):
    """Verify the 6-digit OTP received after forgot-password."""
    AuthService.verify_otp(data)
    return {"message": "OTP verified successfully"}


@router.post("/reset-password")
def reset_password(
    data: ResetPassword,
    db: Session = Depends(get_db)
):
    """Reset password using a verified OTP."""
    AuthService.reset_password(data, db)
    return {"message": "Password reset successfully"}


# ── Permissions Management ───────────────────────────────────────────────────

@router.post("/permissions", response_model=PermissionResponse, status_code=status.HTTP_201_CREATED)
def create_permission(
    data: PermissionCreate,
    _=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create a new permission (Admin only)"""
    return PermissionService.create(data, db)


@router.get("/permissions", response_model=list[PermissionResponse])
def list_permissions(
    _=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """List all system permissions (Admin only)"""
    return PermissionService.get_all(db)


@router.delete("/permissions/{permission_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_permission(
    permission_id: UUID,
    _=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete a permission (Admin only)"""
    PermissionService.delete(permission_id, db)


# ── Role Permissions Management ──────────────────────────────────────────────

@router.post("/roles/{role}/permissions", response_model=list[RolePermissionResponse])
def assign_role_permissions(
    role: UserRole,
    data: RolePermissionAssign,
    _=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Assign permissions to a role (Admin only)"""
    return RolePermissionService.assign_permissions(role, data, db)


@router.get("/roles/{role}/permissions", response_model=list[RolePermissionResponse])
def get_role_permissions(
    role: UserRole,
    _=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all permissions assigned to a role"""
    return RolePermissionService.get_role_permissions(role, db)


@router.delete("/roles/{role}/permissions/{permission_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_role_permission(
    role: UserRole,
    permission_id: UUID,
    _=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Revoke a permission from a role (Admin only)"""
    RolePermissionService.revoke_permission(role, permission_id, db)

