"""
Returns API routes — Sale Returns and Purchase Returns
"""
from uuid import UUID
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.response import ApiResponse, PageParams, success_response
from app.modules.auth.dependencies import get_current_user, get_current_admin
from app.modules.auth.models import User
from app.modules.returns.schema import (
    SaleReturnCreate, SaleReturnResponse,
    PurchaseReturnCreate, PurchaseReturnResponse,
)
from app.modules.returns.service import (
    SaleReturnService, PurchaseReturnService,
)

router = APIRouter(tags=["returns"])


# ── Sale Returns ───────────────────────────────────────────────────────────────

@router.post("/api/returns/sales", response_model=ApiResponse[SaleReturnResponse], status_code=status.HTTP_201_CREATED)
def create_sale_return(
    data: SaleReturnCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Process a Sale Return (Restocks inventory & logs StockMovement IN)"""
    sr = SaleReturnService.create(data, current_admin.id, db)
    sr_response = SaleReturnResponse.model_validate(sr)
    return success_response("Sale return processed successfully", data=sr_response)


@router.get("/api/returns/sales", response_model=ApiResponse[list[SaleReturnResponse]])
def list_sale_returns(
    page_params: PageParams = Depends(),
    _=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List paginated Sale Returns"""
    items, meta = SaleReturnService.get_paginated(db, page_params)
    data = [SaleReturnResponse.model_validate(item) for item in items]
    return success_response("Sale returns retrieved successfully", data=data, meta=meta)


@router.get("/api/returns/sales/{return_id}", response_model=ApiResponse[SaleReturnResponse])
def get_sale_return(return_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """Get Sale Return details by ID"""
    sr = SaleReturnService.get_by_id(return_id, db)
    sr_response = SaleReturnResponse.model_validate(sr)
    return success_response("Sale return details retrieved successfully", data=sr_response)


# ── Purchase Returns ───────────────────────────────────────────────────────────

@router.post("/api/returns/purchases", response_model=ApiResponse[PurchaseReturnResponse], status_code=status.HTTP_201_CREATED)
def create_purchase_return(
    data: PurchaseReturnCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Process a Purchase Return to Supplier (Deducts warehouse stock & logs StockMovement OUT)"""
    pr = PurchaseReturnService.create(data, current_admin.id, db)
    pr_response = PurchaseReturnResponse.model_validate(pr)
    return success_response("Purchase return processed successfully", data=pr_response)


@router.get("/api/returns/purchases", response_model=ApiResponse[list[PurchaseReturnResponse]])
def list_purchase_returns(
    page_params: PageParams = Depends(),
    _=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List paginated Purchase Returns"""
    items, meta = PurchaseReturnService.get_paginated(db, page_params)
    data = [PurchaseReturnResponse.model_validate(item) for item in items]
    return success_response("Purchase returns retrieved successfully", data=data, meta=meta)


@router.get("/api/returns/purchases/{return_id}", response_model=ApiResponse[PurchaseReturnResponse])
def get_purchase_return(return_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """Get Purchase Return details by ID"""
    pr = PurchaseReturnService.get_by_id(return_id, db)
    pr_response = PurchaseReturnResponse.model_validate(pr)
    return success_response("Purchase return details retrieved successfully", data=pr_response)
