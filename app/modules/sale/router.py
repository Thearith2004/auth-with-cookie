"""
Sale API routes — POS checkout, sales history, payment methods, receipts
"""
from uuid import UUID
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.response import ApiResponse, PageParams, success_response
from app.modules.auth.dependencies import get_current_user, get_current_admin
from app.modules.auth.models import User
from app.modules.sale.schema import (
    PaymentMethodCreate, PaymentMethodUpdate, PaymentMethodResponse,
    SaleCheckout, SaleResponse, ReceiptResponse,
)
from app.modules.sale.service import (
    PaymentMethodService, SaleService, ReceiptService,
)

router = APIRouter(tags=["sales"])


# ── Payment Methods ────────────────────────────────────────────────────────────

@router.post("/api/sales/payment-methods", response_model=PaymentMethodResponse, status_code=status.HTTP_201_CREATED)
def create_payment_method(data: PaymentMethodCreate, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Create a payment method (Admin only)"""
    return PaymentMethodService.create(data, db)


@router.get("/api/sales/payment-methods", response_model=list[PaymentMethodResponse])
def list_payment_methods(_=Depends(get_current_user), db: Session = Depends(get_db)):
    """List active payment methods"""
    return PaymentMethodService.get_all(db)


@router.put("/api/sales/payment-methods/{method_id}", response_model=PaymentMethodResponse)
def update_payment_method(
    method_id: UUID,
    data: PaymentMethodUpdate,
    _=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update payment method (Admin only)"""
    return PaymentMethodService.update(method_id, data, db)


# ── Sales / POS Checkout ───────────────────────────────────────────────────────

@router.post("/api/sales/checkout", response_model=ApiResponse[SaleResponse], status_code=status.HTTP_201_CREATED)
def checkout_sale(
    data: SaleCheckout,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Process POS Sale Checkout (Validates stock, deducts inventory, records payments & generates receipt)"""
    sale = SaleService.create_sale(data, current_user.id, db)
    sale_response = SaleResponse.model_validate(sale)
    return success_response("Sale processed successfully", data=sale_response)


@router.get("/api/sales", response_model=ApiResponse[list[SaleResponse]])
def list_sales(
    page_params: PageParams = Depends(),
    _=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List paginated sales history"""
    items, meta = SaleService.get_paginated(db, page_params)
    data = [SaleResponse.model_validate(item) for item in items]
    return success_response("Sales retrieved successfully", data=data, meta=meta)


@router.get("/api/sales/{sale_id}", response_model=ApiResponse[SaleResponse])
def get_sale(sale_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """Get sale details by ID"""
    sale = SaleService.get_by_id(sale_id, db)
    sale_response = SaleResponse.model_validate(sale)
    return success_response("Sale details retrieved successfully", data=sale_response)


# ── Receipts ──────────────────────────────────────────────────────────────────

@router.get("/api/sales/{sale_id}/receipt", response_model=ApiResponse[ReceiptResponse])
def get_receipt(sale_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """Get receipt for a sale"""
    receipt = ReceiptService.get_by_sale_id(sale_id, db)
    receipt_response = ReceiptResponse.model_validate(receipt)
    return success_response("Receipt retrieved successfully", data=receipt_response)
