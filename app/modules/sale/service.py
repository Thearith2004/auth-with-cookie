"""
Sale service — business logic for POS sales checkout, payments, methods, and receipts
"""
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.modules.sale.models import (
    PaymentMethod, Sale, SaleItem, Payment, Receipt
)
from app.modules.sale.enums import SaleStatus, PaymentStatus
from app.modules.sale.schema import (
    PaymentMethodCreate, PaymentMethodUpdate, SaleCheckout
)
from app.modules.inventory.service import WarehouseService, StockService
from app.modules.inventory.models import Stock, StockMovement
from app.modules.inventory.enums import MovementType
from app.modules.product.models import ProductVariant
from app.core.response import PageParams, paginate


# ── PaymentMethodService ───────────────────────────────────────────────────────

class PaymentMethodService:

    @staticmethod
    def create(data: PaymentMethodCreate, db: Session) -> PaymentMethod:
        if db.query(PaymentMethod).filter(PaymentMethod.code == data.code).first():
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Payment method code already exists")
        pm = PaymentMethod(**data.model_dump())
        db.add(pm)
        db.commit()
        db.refresh(pm)
        return pm

    @staticmethod
    def get_all(db: Session) -> list[PaymentMethod]:
        return db.query(PaymentMethod).filter(PaymentMethod.is_active.is_(True)).all()

    @staticmethod
    def get_by_id(method_id: UUID, db: Session) -> PaymentMethod:
        pm = db.query(PaymentMethod).filter(PaymentMethod.id == method_id).first()
        if not pm:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Payment method not found")
        return pm

    @staticmethod
    def update(method_id: UUID, data: PaymentMethodUpdate, db: Session) -> PaymentMethod:
        pm = PaymentMethodService.get_by_id(method_id, db)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(pm, field, value)
        db.commit()
        db.refresh(pm)
        return pm


# ── SaleService ────────────────────────────────────────────────────────────────

class SaleService:

    @staticmethod
    def create_sale(data: SaleCheckout, user_id: UUID, db: Session) -> Sale:
        """Process POS Checkout: validate stock, deduct stock, log movement, record payments & receipt"""
        WarehouseService.get_by_id(data.warehouse_id, db)

        # Generate invoice number if not provided
        invoice_num = data.invoice_number or f"INV-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:4].upper()}"
        if db.query(Sale).filter(Sale.invoice_number == invoice_num).first():
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invoice number already exists")

        # 1. Create Sale shell
        customer_name = data.customer_name
        if data.customer_id:
            from app.modules.customer.models import Customer
            customer = db.query(Customer).filter(Customer.id == data.customer_id).first()
            if customer and not customer_name:
                customer_name = f"{customer.first_name} {customer.last_name}"

        sale = Sale(
            invoice_number=invoice_num,
            warehouse_id=data.warehouse_id,
            user_id=user_id,
            customer_id=data.customer_id,
            customer_name=customer_name,
            status=SaleStatus.COMPLETED,
            subtotal=Decimal("0.00"),
            discount=data.discount,
            tax=data.tax,
            total_amount=Decimal("0.00"),
            paid_amount=Decimal("0.00"),
            change_amount=Decimal("0.00"),
            notes=data.notes
        )
        db.add(sale)
        db.flush()

        # 2. Process Line Items & Deduct Stock
        subtotal = Decimal("0.00")
        item_discounts = Decimal("0.00")

        for item_in in data.items:
            variant = db.query(ProductVariant).filter(ProductVariant.id == item_in.variant_id).first()
            if not variant:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"Product variant {item_in.variant_id} not found")

            # Check stock availability
            stock = db.query(Stock).filter(
                Stock.warehouse_id == data.warehouse_id,
                Stock.variant_id == item_in.variant_id
            ).first()

            available_qty = stock.quantity if stock else 0
            if available_qty < item_in.quantity:
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST,
                    f"Insufficient stock for variant '{variant.name}'. Required: {item_in.quantity}, Available: {available_qty}"
                )

            line_subtotal = Decimal(str(item_in.quantity)) * item_in.unit_price
            line_total = line_subtotal - item_in.discount

            subtotal += line_subtotal
            item_discounts += item_in.discount

            sale_item = SaleItem(
                sale_id=sale.id,
                variant_id=item_in.variant_id,
                quantity=item_in.quantity,
                unit_price=item_in.unit_price,
                discount=item_in.discount,
                total_price=line_total
            )
            db.add(sale_item)

            # Deduct stock
            stock.quantity -= item_in.quantity

            # Log Stock Movement (OUT)
            movement = StockMovement(
                variant_id=item_in.variant_id,
                warehouse_id=data.warehouse_id,
                movement_type=MovementType.OUT,
                quantity=-item_in.quantity,
                reference_type="SALE",
                reference_id=sale.id,
                notes=f"POS Sale Invoice {sale.invoice_number}"
            )
            db.add(movement)

        # Total Calculation
        total_discount = item_discounts + data.discount
        total_amount = (subtotal - total_discount) + data.tax
        sale.subtotal = subtotal
        sale.total_amount = total_amount

        # Update customer loyalty points (1 point per $10)
        if data.customer_id:
            from app.modules.customer.models import Customer
            customer = db.query(Customer).filter(Customer.id == data.customer_id).first()
            if customer:
                points_earned = int(total_amount // Decimal("10"))
                customer.loyalty_points += points_earned

        # 3. Process Payments
        total_paid = Decimal("0.00")
        for pm_in in data.payments:
            pm = PaymentMethodService.get_by_id(pm_in.payment_method_id, db)
            payment = Payment(
                sale_id=sale.id,
                payment_method_id=pm.id,
                amount=pm_in.amount,
                transaction_reference=pm_in.transaction_reference,
                status="SUCCESS"
            )
            db.add(payment)
            total_paid += pm_in.amount

        sale.paid_amount = total_paid
        sale.change_amount = max(Decimal("0.00"), total_paid - total_amount)

        if total_paid >= total_amount:
            sale.payment_status = PaymentStatus.PAID
        elif total_paid > Decimal("0.00"):
            sale.payment_status = PaymentStatus.PARTIAL
        else:
            sale.payment_status = PaymentStatus.UNPAID

        # 4. Generate Receipt
        receipt_num = f"RCP-{sale.invoice_number}"
        receipt = Receipt(
            receipt_number=receipt_num,
            sale_id=sale.id,
            receipt_data=f"Receipt for Invoice {sale.invoice_number} | Total: ${total_amount}"
        )
        db.add(receipt)

        db.commit()
        db.refresh(sale)
        return sale

    @staticmethod
    def get_paginated(db: Session, page_params: PageParams):
        query = db.query(Sale).order_by(Sale.created_at.desc())
        return paginate(query, page_params)

    @staticmethod
    def get_by_id(sale_id: UUID, db: Session) -> Sale:
        sale = db.query(Sale).filter(Sale.id == sale_id).first()
        if not sale:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Sale not found")
        return sale


# ── ReceiptService ─────────────────────────────────────────────────────────────

class ReceiptService:

    @staticmethod
    def get_by_sale_id(sale_id: UUID, db: Session) -> Receipt:
        receipt = db.query(Receipt).filter(Receipt.sale_id == sale_id).first()
        if not receipt:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Receipt not found for this sale")
        return receipt
