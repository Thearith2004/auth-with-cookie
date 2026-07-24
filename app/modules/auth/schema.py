"""
User request/response schemas using Pydantic
"""
from datetime import datetime
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field
from app.modules.auth.enums import UserRole


class UserBase(BaseModel):
    """Base user schema"""
    email: EmailStr
    full_name: Optional[str] = Field(default=None, max_length=255)


class UserCreate(UserBase):
    """Schema for creating user"""
    password: str = Field(min_length=8, max_length=100)
    role: Optional[UserRole] = UserRole.EMPLOYEE


class UserUpdate(BaseModel):
    """Schema for updating user data"""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(default=None, max_length=255)
    password: Optional[str] = Field(default=None, min_length=8, max_length=100)
    role: Optional[UserRole] = None


class UserLogin(BaseModel):
    """Schema for login"""
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)


class UserResponse(BaseModel):
    """Schema for returning user data"""
    id: UUID
    email: EmailStr
    full_name: Optional[str] = Field(default=None, max_length=255)
    is_active: bool
    role: UserRole
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LoginResponse(BaseModel):
    """Login response schema"""
    message: str
    user: UserResponse


class ChangePassword(BaseModel):
    """Schema for changing password (requires current password)"""
    current_password: str
    new_password: str = Field(min_length=8, max_length=100)


class UpdateProfile(BaseModel):
    """Schema for updating profile (email and/or full name)"""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(default=None, max_length=255)


class ForgotPassword(BaseModel):
    """Schema for requesting a password-reset OTP"""
    email: EmailStr


class VerifyOTP(BaseModel):
    """Schema for verifying the OTP sent to the user's email"""
    email: EmailStr
    otp: str = Field(min_length=6, max_length=6)


class ResetPassword(BaseModel):
    """Schema for resetting the password after OTP has been verified"""
    email: EmailStr
    otp: str = Field(min_length=6, max_length=6)
    new_password: str = Field(min_length=8, max_length=100)


# ── Permission Schemas ────────────────────────────────────────────────────────

class PermissionCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=255)


class PermissionResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class RolePermissionAssign(BaseModel):
    permission_ids: List[UUID] = Field(min_items=1)


class RolePermissionResponse(BaseModel):
    id: UUID
    role: UserRole
    permission_id: UUID
    permission: PermissionResponse
    created_at: datetime

    class Config:
        from_attributes = True
