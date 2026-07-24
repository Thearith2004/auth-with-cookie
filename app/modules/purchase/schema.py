"""
Purchase Pydantic schemas
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field
from app.modules.purchase.enums import POStatus


# ── PurchaseOrderItem Schemas ──────────────────────────────────────────────────

class PurchaseOrderItemCreate(BaseModel):
    variant_id: UUID
    quantity_ordered: int = Field(gt=0)
    unit_cost: Decimal = Field(ge=0)


class PurchaseOrderItemResponse(BaseModel):
    id: UUID
    purchase_order_id: UUID
    variant_id: UUID
    quantity_ordered: int
    quantity_received: int
    unit_cost: Decimal
    total_cost: Decimal

    class Config:
        from_attributes = True


# ── PurchaseOrder Schemas ──────────────────────────────────────────────────────

class PurchaseOrderCreate(BaseModel):
    po_number: str = Field(min_length=1, max_length=50)
    supplier_id: UUID
    warehouse_id: UUID
    expected_delivery_date: Optional[datetime] = None
    notes: Optional[str] = None
    items: List[PurchaseOrderItemCreate] = Field(min_items=1)


class PurchaseOrderUpdate(BaseModel):
    expected_delivery_date: Optional[datetime] = None
    notes: Optional[str] = None
    status: Optional[POStatus] = None


class PurchaseOrderResponse(BaseModel):
    id: UUID
    po_number: str
    supplier_id: UUID
    warehouse_id: UUID
    user_id: UUID
    status: POStatus
    order_date: datetime
    expected_delivery_date: Optional[datetime] = None
    total_amount: Decimal
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    items: List[PurchaseOrderItemResponse] = []

    class Config:
        from_attributes = True


# ── GoodsReceiptItem Schemas ───────────────────────────────────────────────────

class GoodsReceiptItemCreate(BaseModel):
    po_item_id: UUID
    variant_id: UUID
    quantity_received: int = Field(gt=0)


class GoodsReceiptItemResponse(BaseModel):
    id: UUID
    goods_receipt_id: UUID
    po_item_id: UUID
    variant_id: UUID
    quantity_received: int

    class Config:
        from_attributes = True


# ── GoodsReceipt Schemas ───────────────────────────────────────────────────────

class GoodsReceiptCreate(BaseModel):
    gr_number: str = Field(min_length=1, max_length=50)
    purchase_order_id: UUID
    notes: Optional[str] = None
    items: List[GoodsReceiptItemCreate] = Field(min_items=1)


class GoodsReceiptResponse(BaseModel):
    id: UUID
    gr_number: str
    purchase_order_id: UUID
    warehouse_id: UUID
    received_by_user_id: UUID
    received_date: datetime
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    items: List[GoodsReceiptItemResponse] = []

    class Config:
        from_attributes = True
