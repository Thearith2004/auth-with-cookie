"""
Sale Pydantic schemas
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field
from app.modules.sale.enums import SaleStatus, PaymentStatus


# ── PaymentMethod Schemas ──────────────────────────────────────────────────────

class PaymentMethodBase(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=100)
    is_active: Optional[bool] = True


class PaymentMethodCreate(PaymentMethodBase):
    pass


class PaymentMethodUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    is_active: Optional[bool] = None


class PaymentMethodResponse(BaseModel):
    id: UUID
    code: str
    name: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ── SaleItem Schemas ───────────────────────────────────────────────────────────

class SaleItemCreate(BaseModel):
    variant_id: UUID
    quantity: int = Field(gt=0)
    unit_price: Decimal = Field(ge=0)
    discount: Optional[Decimal] = Field(default=Decimal("0.00"), ge=0)


class SaleItemResponse(BaseModel):
    id: UUID
    sale_id: UUID
    variant_id: UUID
    quantity: int
    unit_price: Decimal
    discount: Decimal
    total_price: Decimal

    class Config:
        from_attributes = True


# ── Payment Schemas ───────────────────────────────────────────────────────────

class PaymentCreate(BaseModel):
    payment_method_id: UUID
    amount: Decimal = Field(gt=0)
    transaction_reference: Optional[str] = Field(default=None, max_length=100)


class PaymentResponse(BaseModel):
    id: UUID
    sale_id: UUID
    payment_method_id: UUID
    amount: Decimal
    transaction_reference: Optional[str] = None
    status: str
    paid_at: datetime
    created_at: datetime

    class Config:
        from_attributes = True


# ── Receipt Schemas ───────────────────────────────────────────────────────────

class ReceiptResponse(BaseModel):
    id: UUID
    receipt_number: str
    sale_id: UUID
    issued_at: datetime
    receipt_data: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ── Sale Schemas ──────────────────────────────────────────────────────────────

class SaleCheckout(BaseModel):
    invoice_number: Optional[str] = Field(default=None, max_length=50)  # Auto-generated if None
    warehouse_id: UUID
    customer_id: Optional[UUID] = None
    customer_name: Optional[str] = Field(default=None, max_length=255)
    discount: Optional[Decimal] = Field(default=Decimal("0.00"), ge=0)
    tax: Optional[Decimal] = Field(default=Decimal("0.00"), ge=0)
    notes: Optional[str] = None
    items: List[SaleItemCreate] = Field(min_items=1)
    payments: List[PaymentCreate] = Field(min_items=1)


class SaleResponse(BaseModel):
    id: UUID
    invoice_number: str
    warehouse_id: UUID
    user_id: UUID
    customer_id: Optional[UUID] = None
    customer_name: Optional[str] = None
    status: SaleStatus
    payment_status: PaymentStatus
    subtotal: Decimal
    discount: Decimal
    tax: Decimal
    total_amount: Decimal
    paid_amount: Decimal
    change_amount: Decimal
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    items: List[SaleItemResponse] = []
    payments: List[PaymentResponse] = []
    receipt: Optional[ReceiptResponse] = None

    class Config:
        from_attributes = True
