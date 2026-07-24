"""
Supplier API routes — suppliers and supplier contacts
"""
from uuid import UUID
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.modules.auth.dependencies import get_current_user, get_current_admin
from app.modules.supplier.schema import (
    SupplierCreate, SupplierUpdate, SupplierResponse,
    SupplierContactCreate, SupplierContactUpdate, SupplierContactResponse,
)
from app.modules.supplier.service import SupplierService, SupplierContactService

router = APIRouter(tags=["suppliers"])


# ── Suppliers ──────────────────────────────────────────────────────────────────

@router.post("/api/suppliers", response_model=SupplierResponse, status_code=status.HTTP_201_CREATED)
def create_supplier(data: SupplierCreate, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Create a supplier (Admin only)"""
    return SupplierService.create(data, db)


@router.get("/api/suppliers", response_model=list[SupplierResponse])
def list_suppliers(_=Depends(get_current_user), db: Session = Depends(get_db)):
    """List all suppliers"""
    return SupplierService.get_all(db)


@router.get("/api/suppliers/{supplier_id}", response_model=SupplierResponse)
def get_supplier(supplier_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """Get supplier details by ID"""
    return SupplierService.get_by_id(supplier_id, db)


@router.put("/api/suppliers/{supplier_id}", response_model=SupplierResponse)
def update_supplier(supplier_id: UUID, data: SupplierUpdate, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Update a supplier (Admin only)"""
    return SupplierService.update(supplier_id, data, db)


@router.delete("/api/suppliers/{supplier_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_supplier(supplier_id: UUID, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Delete a supplier (Admin only)"""
    SupplierService.delete(supplier_id, db)


# ── Supplier Contacts ──────────────────────────────────────────────────────────

@router.post("/api/suppliers/{supplier_id}/contacts", response_model=SupplierContactResponse, status_code=status.HTTP_201_CREATED)
def create_supplier_contact(
    supplier_id: UUID,
    data: SupplierContactCreate,
    _=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Add a contact person to a supplier (Admin only)"""
    return SupplierContactService.create(supplier_id, data, db)


@router.get("/api/suppliers/{supplier_id}/contacts", response_model=list[SupplierContactResponse])
def list_supplier_contacts(supplier_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """List all contact persons for a supplier"""
    return SupplierContactService.get_by_supplier(supplier_id, db)


@router.put("/api/suppliers/{supplier_id}/contacts/{contact_id}", response_model=SupplierContactResponse)
def update_supplier_contact(
    supplier_id: UUID,
    contact_id: UUID,
    data: SupplierContactUpdate,
    _=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update a supplier contact person (Admin only)"""
    return SupplierContactService.update(supplier_id, contact_id, data, db)


@router.delete("/api/suppliers/{supplier_id}/contacts/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_supplier_contact(
    supplier_id: UUID,
    contact_id: UUID,
    _=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete a supplier contact person (Admin only)"""
    SupplierContactService.delete(supplier_id, contact_id, db)
