"""
Product module Pydantic schemas
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field


# ── Brand ─────────────────────────────────────────────────────────────────────

class BrandBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    logo_url: Optional[str] = Field(default=None, max_length=500)
    is_active: Optional[bool] = True


class BrandCreate(BrandBase):
    pass


class BrandUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = None
    logo_url: Optional[str] = Field(default=None, max_length=500)
    is_active: Optional[bool] = None


class BrandResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str] = None
    logo_url: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ── ProductImage ───────────────────────────────────────────────────────────────

class ProductImageCreate(BaseModel):
    url: str = Field(max_length=500)
    alt_text: Optional[str] = Field(default=None, max_length=255)
    is_primary: Optional[bool] = False
    sort_order: Optional[int] = 0


class ProductImageResponse(BaseModel):
    id: UUID
    product_id: UUID
    url: str
    alt_text: Optional[str] = None
    is_primary: bool
    sort_order: int
    created_at: datetime

    class Config:
        from_attributes = True


# ── ProductVariant ─────────────────────────────────────────────────────────────

class ProductVariantCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    sku: Optional[str] = Field(default=None, max_length=100)
    price: Optional[Decimal] = Field(default=None, ge=0)
    stock: Optional[int] = Field(default=0, ge=0)
    is_active: Optional[bool] = True


class ProductVariantUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    sku: Optional[str] = Field(default=None, max_length=100)
    price: Optional[Decimal] = Field(default=None, ge=0)
    stock: Optional[int] = Field(default=None, ge=0)
    is_active: Optional[bool] = None


class ProductVariantResponse(BaseModel):
    id: UUID
    product_id: UUID
    name: str
    sku: Optional[str] = None
    price: Optional[Decimal] = None
    stock: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ── Product ────────────────────────────────────────────────────────────────────

class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    base_price: Decimal = Field(ge=0)
    category_id: Optional[UUID] = None
    brand_id: Optional[UUID] = None
    is_active: Optional[bool] = True


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = None
    base_price: Optional[Decimal] = Field(default=None, ge=0)
    category_id: Optional[UUID] = None
    brand_id: Optional[UUID] = None
    is_active: Optional[bool] = None


class ProductResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str] = None
    base_price: Decimal
    category_id: Optional[UUID] = None
    brand_id: Optional[UUID] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    variants: List[ProductVariantResponse] = []
    images: List[ProductImageResponse] = []

    class Config:
        from_attributes = True


class ProductListResponse(BaseModel):
    """Lightweight product list (no variants/images)"""
    id: UUID
    name: str
    base_price: Decimal
    category_id: Optional[UUID] = None
    brand_id: Optional[UUID] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
