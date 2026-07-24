"""
Returns Pydantic schemas
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field
from app.modules.returns.enums import ReturnStatus


# ── SaleReturnItem Schemas ─────────────────────────────────────────────────────

class SaleReturnItemCreate(BaseModel):
    sale_item_id: UUID
    variant_id: UUID
    quantity: int = Field(gt=0)
    refund_unit_price: Decimal = Field(ge=0)


class SaleReturnItemResponse(BaseModel):
    id: UUID
    sale_return_id: UUID
    sale_item_id: UUID
    variant_id: UUID
    quantity: int
    refund_unit_price: Decimal
    total_refund: Decimal

    class Config:
        from_attributes = True


# ── SaleReturn Schemas ─────────────────────────────────────────────────────────

class SaleReturnCreate(BaseModel):
    return_number: Optional[str] = Field(default=None, max_length=50)
    sale_id: UUID
    reason: Optional[str] = Field(default=None, max_length=255)
    notes: Optional[str] = None
    items: List[SaleReturnItemCreate] = Field(min_items=1)


class SaleReturnResponse(BaseModel):
    id: UUID
    return_number: str
    sale_id: UUID
    warehouse_id: UUID
    user_id: UUID
    status: ReturnStatus
    total_refund_amount: Decimal
    reason: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    items: List[SaleReturnItemResponse] = []

    class Config:
        from_attributes = True


# ── PurchaseReturnItem Schemas ─────────────────────────────────────────────────

class PurchaseReturnItemCreate(BaseModel):
    po_item_id: UUID
    variant_id: UUID
    quantity: int = Field(gt=0)
    unit_cost: Decimal = Field(ge=0)


class PurchaseReturnItemResponse(BaseModel):
    id: UUID
    purchase_return_id: UUID
    po_item_id: UUID
    variant_id: UUID
    quantity: int
    unit_cost: Decimal
    total_refund: Decimal

    class Config:
        from_attributes = True


# ── PurchaseReturn Schemas ─────────────────────────────────────────────────────

class PurchaseReturnCreate(BaseModel):
    return_number: Optional[str] = Field(default=None, max_length=50)
    purchase_order_id: UUID
    reason: Optional[str] = Field(default=None, max_length=255)
    notes: Optional[str] = None
    items: List[PurchaseReturnItemCreate] = Field(min_items=1)


class PurchaseReturnResponse(BaseModel):
    id: UUID
    return_number: str
    purchase_order_id: UUID
    supplier_id: UUID
    warehouse_id: UUID
    user_id: UUID
    status: ReturnStatus
    total_refund_amount: Decimal
    reason: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    items: List[PurchaseReturnItemResponse] = []

    class Config:
        from_attributes = True
