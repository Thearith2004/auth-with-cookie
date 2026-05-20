"""
User request/response schemas using Pydantic
"""

from datetime import datetime
from typing import Optional

from pydantic import (
    BaseModel,
    EmailStr,
    Field
)


class UserBase(BaseModel):
    """
    Base user schema
    """

    email: EmailStr

    full_name: Optional[str] = Field(
        default=None,
        max_length=255
    )


class UserCreate(UserBase):
    """
    Schema for creating user
    """

    password: str = Field(
        min_length=8,
        max_length=100
    )


class UserUpdate(BaseModel):
    """
    Schema for updating user data
    """

    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(
        default=None,
        max_length=255
    )
    password: Optional[str] = Field(
        default=None,
        min_length=8,
        max_length=100
    )


class UserLogin(BaseModel):
    """
    Schema for login
    """

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=100
    )


class UserResponse(BaseModel):
    """
    Schema for returning user data
    """

    id: int
    email: EmailStr
    full_name: Optional[str] = Field(
        default=None,
        max_length=255
    )
    is_active: bool
    is_admin: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LoginResponse(BaseModel):
    """
    Login response schema
    """

    message: str
    user: UserResponse


class ChangePassword(BaseModel):
    """
    Schema for changing password
    """

    current_password: str
    new_password: str = Field(
        min_length=8,
        max_length=100
    )