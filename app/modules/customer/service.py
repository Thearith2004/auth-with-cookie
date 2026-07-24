"""
Customer service — business logic for customer groups and customers
"""
from uuid import UUID
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.modules.customer.models import CustomerGroup, Customer
from app.modules.customer.schema import (
    CustomerGroupCreate, CustomerGroupUpdate,
    CustomerCreate, CustomerUpdate,
)
from app.core.response import PageParams, paginate


# ── CustomerGroupService ───────────────────────────────────────────────────────

class CustomerGroupService:

    @staticmethod
    def create(data: CustomerGroupCreate, db: Session) -> CustomerGroup:
        if db.query(CustomerGroup).filter(CustomerGroup.code == data.code).first():
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Customer group code already exists")
        cg = CustomerGroup(**data.model_dump())
        db.add(cg)
        db.commit()
        db.refresh(cg)
        return cg

    @staticmethod
    def get_all(db: Session) -> list[CustomerGroup]:
        return db.query(CustomerGroup).all()

    @staticmethod
    def get_by_id(group_id: UUID, db: Session) -> CustomerGroup:
        cg = db.query(CustomerGroup).filter(CustomerGroup.id == group_id).first()
        if not cg:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Customer group not found")
        return cg

    @staticmethod
    def update(group_id: UUID, data: CustomerGroupUpdate, db: Session) -> CustomerGroup:
        cg = CustomerGroupService.get_by_id(group_id, db)
        if data.code is not None and data.code != cg.code:
            if db.query(CustomerGroup).filter(CustomerGroup.code == data.code, CustomerGroup.id != group_id).first():
                raise HTTPException(status.HTTP_400_BAD_REQUEST, "Customer group code already exists")
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(cg, field, value)
        db.commit()
        db.refresh(cg)
        return cg

    @staticmethod
    def delete(group_id: UUID, db: Session) -> None:
        cg = CustomerGroupService.get_by_id(group_id, db)
        db.delete(cg)
        db.commit()


# ── CustomerService ────────────────────────────────────────────────────────────

class CustomerService:

    @staticmethod
    def create(data: CustomerCreate, db: Session) -> Customer:
        if db.query(Customer).filter(Customer.code == data.code).first():
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Customer code already exists")

        if data.customer_group_id:
            CustomerGroupService.get_by_id(data.customer_group_id, db)

        customer = Customer(**data.model_dump())
        db.add(customer)
        db.commit()
        db.refresh(customer)
        return customer

    @staticmethod
    def get_paginated(db: Session, page_params: PageParams):
        query = db.query(Customer).order_by(Customer.created_at.desc())
        return paginate(query, page_params)

    @staticmethod
    def get_all(db: Session) -> list[Customer]:
        return db.query(Customer).all()

    @staticmethod
    def get_by_id(customer_id: UUID, db: Session) -> Customer:
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Customer not found")
        return customer

    @staticmethod
    def update(customer_id: UUID, data: CustomerUpdate, db: Session) -> Customer:
        customer = CustomerService.get_by_id(customer_id, db)
        if data.code is not None and data.code != customer.code:
            if db.query(Customer).filter(Customer.code == data.code, Customer.id != customer_id).first():
                raise HTTPException(status.HTTP_400_BAD_REQUEST, "Customer code already exists")

        if data.customer_group_id:
            CustomerGroupService.get_by_id(data.customer_group_id, db)

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(customer, field, value)
        db.commit()
        db.refresh(customer)
        return customer

    @staticmethod
    def delete(customer_id: UUID, db: Session) -> None:
        customer = CustomerService.get_by_id(customer_id, db)
        db.delete(customer)
        db.commit()
