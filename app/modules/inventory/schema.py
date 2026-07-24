"""
Inventory Pydantic schemas
"""
from datetime import datetime
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field
from app.modules.inventory.enums import MovementType, TransferStatus


# ── Warehouse Schemas ─────────────────────────────────────────────────────────

class WarehouseBase(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=255)
    address: Optional[str] = None
    is_active: Optional[bool] = True


class WarehouseCreate(WarehouseBase):
    pass


class WarehouseUpdate(BaseModel):
    code: Optional[str] = Field(default=None, min_length=1, max_length=50)
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    address: Optional[str] = None
    is_active: Optional[bool] = None


class WarehouseResponse(BaseModel):
    id: UUID
    code: str
    name: str
    address: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ── Stock Schemas ─────────────────────────────────────────────────────────────

class StockResponse(BaseModel):
    id: UUID
    variant_id: UUID
    warehouse_id: UUID
    quantity: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ── StockMovement Schemas ──────────────────────────────────────────────────────

class StockMovementResponse(BaseModel):
    id: UUID
    variant_id: UUID
    warehouse_id: UUID
    movement_type: MovementType
    quantity: int
    reference_type: Optional[str] = None
    reference_id: Optional[UUID] = None
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ── StockAdjustment Schemas ────────────────────────────────────────────────────

class StockAdjustmentItemCreate(BaseModel):
    variant_id: UUID
    new_quantity: int = Field(ge=0)


class StockAdjustmentItemResponse(BaseModel):
    id: UUID
    adjustment_id: UUID
    variant_id: UUID
    old_quantity: int
    new_quantity: int

    class Config:
        from_attributes = True


class StockAdjustmentCreate(BaseModel):
    warehouse_id: UUID
    reason: str = Field(min_length=1, max_length=255)
    notes: Optional[str] = None
    items: List[StockAdjustmentItemCreate] = Field(min_items=1)


class StockAdjustmentResponse(BaseModel):
    id: UUID
    warehouse_id: UUID
    user_id: UUID
    reason: str
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    items: List[StockAdjustmentItemResponse] = []

    class Config:
        from_attributes = True


# ── InventoryTransfer Schemas ──────────────────────────────────────────────────

class InventoryTransferItemCreate(BaseModel):
    variant_id: UUID
    quantity: int = Field(gt=0)


class InventoryTransferItemResponse(BaseModel):
    id: UUID
    transfer_id: UUID
    variant_id: UUID
    quantity: int

    class Config:
        from_attributes = True


class InventoryTransferCreate(BaseModel):
    from_warehouse_id: UUID
    to_warehouse_id: UUID
    notes: Optional[str] = None
    items: List[InventoryTransferItemCreate] = Field(min_items=1)


class InventoryTransferStatusUpdate(BaseModel):
    status: TransferStatus  # COMPLETED or CANCELLED


class InventoryTransferResponse(BaseModel):
    id: UUID
    from_warehouse_id: UUID
    to_warehouse_id: UUID
    user_id: UUID
    status: TransferStatus
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    items: List[InventoryTransferItemResponse] = []

    class Config:
        from_attributes = True
