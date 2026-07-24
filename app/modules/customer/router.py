"""
Customer API routes — Customer Groups & Customers Management
"""
from uuid import UUID
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.response import ApiResponse, PageParams, success_response
from app.modules.auth.dependencies import get_current_user, get_current_admin
from app.modules.customer.schema import (
    CustomerGroupCreate, CustomerGroupUpdate, CustomerGroupResponse,
    CustomerCreate, CustomerUpdate, CustomerResponse,
)
from app.modules.customer.service import (
    CustomerGroupService, CustomerService,
)

router = APIRouter(tags=["customers"])


# ── Customer Groups ────────────────────────────────────────────────────────────

@router.post("/api/customers/groups", response_model=ApiResponse[CustomerGroupResponse], status_code=status.HTTP_201_CREATED)
def create_customer_group(data: CustomerGroupCreate, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Create a customer group (Admin only)"""
    cg = CustomerGroupService.create(data, db)
    return success_response("Customer group created successfully", data=CustomerGroupResponse.model_validate(cg))


@router.get("/api/customers/groups", response_model=ApiResponse[list[CustomerGroupResponse]])
def list_customer_groups(_=Depends(get_current_user), db: Session = Depends(get_db)):
    """List all customer groups"""
    groups = CustomerGroupService.get_all(db)
    data = [CustomerGroupResponse.model_validate(g) for g in groups]
    return success_response("Customer groups retrieved successfully", data=data)


@router.get("/api/customers/groups/{group_id}", response_model=ApiResponse[CustomerGroupResponse])
def get_customer_group(group_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """Get customer group details by ID"""
    cg = CustomerGroupService.get_by_id(group_id, db)
    return success_response("Customer group retrieved successfully", data=CustomerGroupResponse.model_validate(cg))


@router.put("/api/customers/groups/{group_id}", response_model=ApiResponse[CustomerGroupResponse])
def update_customer_group(group_id: UUID, data: CustomerGroupUpdate, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Update a customer group (Admin only)"""
    cg = CustomerGroupService.update(group_id, data, db)
    return success_response("Customer group updated successfully", data=CustomerGroupResponse.model_validate(cg))


@router.delete("/api/customers/groups/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer_group(group_id: UUID, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Delete a customer group (Admin only)"""
    CustomerGroupService.delete(group_id, db)


# ── Customers ──────────────────────────────────────────────────────────────────

@router.post("/api/customers", response_model=ApiResponse[CustomerResponse], status_code=status.HTTP_201_CREATED)
def create_customer(data: CustomerCreate, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """Create a new customer profile"""
    customer = CustomerService.create(data, db)
    return success_response("Customer created successfully", data=CustomerResponse.model_validate(customer))


@router.get("/api/customers", response_model=ApiResponse[list[CustomerResponse]])
def list_customers(
    page_params: PageParams = Depends(),
    _=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List paginated customer profiles"""
    items, meta = CustomerService.get_paginated(db, page_params)
    data = [CustomerResponse.model_validate(c) for c in items]
    return success_response("Customers retrieved successfully", data=data, meta=meta)


@router.get("/api/customers/{customer_id}", response_model=ApiResponse[CustomerResponse])
def get_customer(customer_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """Get customer profile by ID"""
    customer = CustomerService.get_by_id(customer_id, db)
    return success_response("Customer retrieved successfully", data=CustomerResponse.model_validate(customer))


@router.put("/api/customers/{customer_id}", response_model=ApiResponse[CustomerResponse])
def update_customer(customer_id: UUID, data: CustomerUpdate, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """Update a customer profile"""
    customer = CustomerService.update(customer_id, data, db)
    return success_response("Customer updated successfully", data=CustomerResponse.model_validate(customer))


@router.delete("/api/customers/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer(customer_id: UUID, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Delete a customer profile (Admin only)"""
    CustomerService.delete(customer_id, db)
