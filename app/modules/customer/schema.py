"""
Customer Pydantic schemas
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field


# ── CustomerGroup Schemas ──────────────────────────────────────────────────────

class CustomerGroupBase(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=100)
    discount_percentage: Optional[Decimal] = Field(default=Decimal("0.00"), ge=0, le=100)
    description: Optional[str] = None


class CustomerGroupCreate(CustomerGroupBase):
    pass


class CustomerGroupUpdate(BaseModel):
    code: Optional[str] = Field(default=None, min_length=1, max_length=50)
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    discount_percentage: Optional[Decimal] = Field(default=None, ge=0, le=100)
    description: Optional[str] = None


class CustomerGroupResponse(BaseModel):
    id: UUID
    code: str
    name: str
    discount_percentage: Decimal
    description: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ── Customer Schemas ──────────────────────────────────────────────────────────

class CustomerBase(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    customer_group_id: Optional[UUID] = None
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, max_length=50)
    address: Optional[str] = None
    is_active: Optional[bool] = True


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    code: Optional[str] = Field(default=None, min_length=1, max_length=50)
    customer_group_id: Optional[UUID] = None
    first_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, max_length=50)
    address: Optional[str] = None
    is_active: Optional[bool] = None


class CustomerResponse(BaseModel):
    id: UUID
    code: str
    customer_group_id: Optional[UUID] = None
    first_name: str
    last_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    loyalty_points: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    customer_group: Optional[CustomerGroupResponse] = None

    class Config:
        from_attributes = True
