"""
Supplier service — business logic for suppliers and supplier contacts
"""
from uuid import UUID
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.modules.supplier.models import Supplier, SupplierContact
from app.modules.supplier.schema import (
    SupplierCreate, SupplierUpdate,
    SupplierContactCreate, SupplierContactUpdate,
)


# ── SupplierService ────────────────────────────────────────────────────────────

class SupplierService:

    @staticmethod
    def create(data: SupplierCreate, db: Session) -> Supplier:
        if db.query(Supplier).filter(Supplier.code == data.code).first():
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Supplier code already exists")
        supplier = Supplier(**data.model_dump())
        db.add(supplier)
        db.commit()
        db.refresh(supplier)
        return supplier

    @staticmethod
    def get_all(db: Session) -> list[Supplier]:
        return db.query(Supplier).all()

    @staticmethod
    def get_by_id(supplier_id: UUID, db: Session) -> Supplier:
        supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
        if not supplier:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Supplier not found")
        return supplier

    @staticmethod
    def update(supplier_id: UUID, data: SupplierUpdate, db: Session) -> Supplier:
        supplier = SupplierService.get_by_id(supplier_id, db)
        if data.code is not None and data.code != supplier.code:
            if db.query(Supplier).filter(Supplier.code == data.code, Supplier.id != supplier_id).first():
                raise HTTPException(status.HTTP_400_BAD_REQUEST, "Supplier code already exists")
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(supplier, field, value)
        db.commit()
        db.refresh(supplier)
        return supplier

    @staticmethod
    def delete(supplier_id: UUID, db: Session) -> None:
        supplier = SupplierService.get_by_id(supplier_id, db)
        db.delete(supplier)
        db.commit()


# ── SupplierContactService ─────────────────────────────────────────────────────

class SupplierContactService:

    @staticmethod
    def create(supplier_id: UUID, data: SupplierContactCreate, db: Session) -> SupplierContact:
        SupplierService.get_by_id(supplier_id, db)

        if data.is_primary:
            db.query(SupplierContact).filter(
                SupplierContact.supplier_id == supplier_id,
                SupplierContact.is_primary.is_(True)
            ).update({"is_primary": False})

        contact = SupplierContact(supplier_id=supplier_id, **data.model_dump())
        db.add(contact)
        db.commit()
        db.refresh(contact)
        return contact

    @staticmethod
    def get_by_supplier(supplier_id: UUID, db: Session) -> list[SupplierContact]:
        SupplierService.get_by_id(supplier_id, db)
        return db.query(SupplierContact).filter(SupplierContact.supplier_id == supplier_id).all()

    @staticmethod
    def get_by_id(supplier_id: UUID, contact_id: UUID, db: Session) -> SupplierContact:
        contact = db.query(SupplierContact).filter(
            SupplierContact.id == contact_id,
            SupplierContact.supplier_id == supplier_id
        ).first()
        if not contact:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Supplier contact not found")
        return contact

    @staticmethod
    def update(supplier_id: UUID, contact_id: UUID, data: SupplierContactUpdate, db: Session) -> SupplierContact:
        contact = SupplierContactService.get_by_id(supplier_id, contact_id, db)

        if data.is_primary:
            db.query(SupplierContact).filter(
                SupplierContact.supplier_id == supplier_id,
                SupplierContact.id != contact_id,
                SupplierContact.is_primary.is_(True)
            ).update({"is_primary": False})

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(contact, field, value)
        db.commit()
        db.refresh(contact)
        return contact

    @staticmethod
    def delete(supplier_id: UUID, contact_id: UUID, db: Session) -> None:
        contact = SupplierContactService.get_by_id(supplier_id, contact_id, db)
        db.delete(contact)
        db.commit()
