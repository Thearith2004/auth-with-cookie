"""
Purchase API routes — purchase orders & goods receipts
"""
from uuid import UUID
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.modules.auth.dependencies import get_current_user, get_current_admin
from app.modules.auth.models import User
from app.modules.purchase.schema import (
    PurchaseOrderCreate, PurchaseOrderUpdate, PurchaseOrderResponse,
    GoodsReceiptCreate, GoodsReceiptResponse,
)
from app.modules.purchase.service import PurchaseOrderService, GoodsReceiptService

router = APIRouter(tags=["purchases"])


# ── Purchase Orders ────────────────────────────────────────────────────────────

@router.post("/api/purchases/orders", response_model=PurchaseOrderResponse, status_code=status.HTTP_201_CREATED)
def create_purchase_order(
    data: PurchaseOrderCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create a Purchase Order (Admin only)"""
    return PurchaseOrderService.create(data, current_admin.id, db)


@router.get("/api/purchases/orders", response_model=list[PurchaseOrderResponse])
def list_purchase_orders(_=Depends(get_current_user), db: Session = Depends(get_db)):
    """List all Purchase Orders"""
    return PurchaseOrderService.get_all(db)


@router.get("/api/purchases/orders/{po_id}", response_model=PurchaseOrderResponse)
def get_purchase_order(po_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """Get Purchase Order details by ID"""
    return PurchaseOrderService.get_by_id(po_id, db)


@router.put("/api/purchases/orders/{po_id}", response_model=PurchaseOrderResponse)
def update_purchase_order(
    po_id: UUID,
    data: PurchaseOrderUpdate,
    _=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update Purchase Order status/notes (Admin only)"""
    return PurchaseOrderService.update(po_id, data, db)


# ── Goods Receipts ─────────────────────────────────────────────────────────────

@router.post("/api/purchases/goods-receipts", response_model=GoodsReceiptResponse, status_code=status.HTTP_201_CREATED)
def create_goods_receipt(
    data: GoodsReceiptCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Receive inventory against a Purchase Order (Admin only)"""
    return GoodsReceiptService.create(data, current_admin.id, db)


@router.get("/api/purchases/goods-receipts", response_model=list[GoodsReceiptResponse])
def list_goods_receipts(_=Depends(get_current_user), db: Session = Depends(get_db)):
    """List all Goods Receipts"""
    return GoodsReceiptService.get_all(db)


@router.get("/api/purchases/goods-receipts/{gr_id}", response_model=GoodsReceiptResponse)
def get_goods_receipt(gr_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """Get Goods Receipt details by ID"""
    return GoodsReceiptService.get_by_id(gr_id, db)
