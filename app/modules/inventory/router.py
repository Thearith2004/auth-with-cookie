"""
Inventory API routes — warehouses, stocks, movements, adjustments, transfers
"""
from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.modules.auth.dependencies import get_current_user, get_current_admin
from app.modules.auth.models import User
from app.modules.inventory.schema import (
    WarehouseCreate, WarehouseUpdate, WarehouseResponse,
    StockResponse, StockMovementResponse,
    StockAdjustmentCreate, StockAdjustmentResponse,
    InventoryTransferCreate, InventoryTransferStatusUpdate, InventoryTransferResponse,
)
from app.modules.inventory.service import (
    WarehouseService, StockService, StockMovementService,
    StockAdjustmentService, InventoryTransferService,
)

router = APIRouter(tags=["inventory"])


# ── Warehouses ─────────────────────────────────────────────────────────────────

@router.post("/api/warehouses", response_model=WarehouseResponse, status_code=status.HTTP_201_CREATED)
def create_warehouse(data: WarehouseCreate, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Create a warehouse (Admin only)"""
    return WarehouseService.create(data, db)


@router.get("/api/warehouses", response_model=list[WarehouseResponse])
def list_warehouses(_=Depends(get_current_user), db: Session = Depends(get_db)):
    """List all warehouses"""
    return WarehouseService.get_all(db)


@router.get("/api/warehouses/{warehouse_id}", response_model=WarehouseResponse)
def get_warehouse(warehouse_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """Get warehouse by ID"""
    return WarehouseService.get_by_id(warehouse_id, db)


@router.put("/api/warehouses/{warehouse_id}", response_model=WarehouseResponse)
def update_warehouse(warehouse_id: UUID, data: WarehouseUpdate, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Update a warehouse (Admin only)"""
    return WarehouseService.update(warehouse_id, data, db)


@router.delete("/api/warehouses/{warehouse_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_warehouse(warehouse_id: UUID, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Delete a warehouse (Admin only)"""
    WarehouseService.delete(warehouse_id, db)


# ── Stocks ─────────────────────────────────────────────────────────────────────

@router.get("/api/inventory/stocks", response_model=list[StockResponse])
def get_stocks(
    warehouse_id: Optional[UUID] = Query(default=None),
    variant_id: Optional[UUID] = Query(default=None),
    _=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Query current stock levels by warehouse and/or product variant"""
    return StockService.get_stocks(db, warehouse_id=warehouse_id, variant_id=variant_id)


# ── Stock Movements ────────────────────────────────────────────────────────────

@router.get("/api/inventory/movements", response_model=list[StockMovementResponse])
def get_stock_movements(
    warehouse_id: Optional[UUID] = Query(default=None),
    variant_id: Optional[UUID] = Query(default=None),
    _=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Audit log of all stock movements"""
    return StockMovementService.get_movements(db, warehouse_id=warehouse_id, variant_id=variant_id)


# ── Stock Adjustments ──────────────────────────────────────────────────────────

@router.post("/api/inventory/adjustments", response_model=StockAdjustmentResponse, status_code=status.HTTP_201_CREATED)
def create_stock_adjustment(
    data: StockAdjustmentCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create a stock adjustment (Admin only)"""
    return StockAdjustmentService.create(data, current_admin.id, db)


@router.get("/api/inventory/adjustments", response_model=list[StockAdjustmentResponse])
def list_stock_adjustments(_=Depends(get_current_user), db: Session = Depends(get_db)):
    """List all stock adjustments"""
    return StockAdjustmentService.get_all(db)


@router.get("/api/inventory/adjustments/{adjustment_id}", response_model=StockAdjustmentResponse)
def get_stock_adjustment(adjustment_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """Get stock adjustment details by ID"""
    return StockAdjustmentService.get_by_id(adjustment_id, db)


# ── Inventory Transfers ────────────────────────────────────────────────────────

@router.post("/api/inventory/transfers", response_model=InventoryTransferResponse, status_code=status.HTTP_201_CREATED)
def create_inventory_transfer(
    data: InventoryTransferCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create an inventory transfer (Admin only, status defaults to PENDING)"""
    return InventoryTransferService.create(data, current_admin.id, db)


@router.get("/api/inventory/transfers", response_model=list[InventoryTransferResponse])
def list_inventory_transfers(_=Depends(get_current_user), db: Session = Depends(get_db)):
    """List all inventory transfers"""
    return InventoryTransferService.get_all(db)


@router.get("/api/inventory/transfers/{transfer_id}", response_model=InventoryTransferResponse)
def get_inventory_transfer(transfer_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """Get inventory transfer details by ID"""
    return InventoryTransferService.get_by_id(transfer_id, db)


@router.put("/api/inventory/transfers/{transfer_id}/status", response_model=InventoryTransferResponse)
def update_transfer_status(
    transfer_id: UUID,
    data: InventoryTransferStatusUpdate,
    _=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Approve/Complete or Cancel an inventory transfer (Admin only)"""
    return InventoryTransferService.update_status(transfer_id, data, db)
