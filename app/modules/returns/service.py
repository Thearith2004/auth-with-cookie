"""
Returns service — business logic for Sale Returns and Purchase Returns
"""
import uuid
from datetime import datetime
from decimal import Decimal
from uuid import UUID
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.modules.returns.models import (
    SaleReturn, SaleReturnItem,
    PurchaseReturn, PurchaseReturnItem
)
from app.modules.returns.enums import ReturnStatus
from app.modules.returns.schema import SaleReturnCreate, PurchaseReturnCreate
from app.modules.sale.service import SaleService
from app.modules.sale.models import SaleItem
from app.modules.sale.enums import SaleStatus, PaymentStatus
from app.modules.purchase.service import PurchaseOrderService
from app.modules.purchase.models import PurchaseOrderItem
from app.modules.inventory.service import StockService
from app.modules.inventory.models import Stock, StockMovement
from app.modules.inventory.enums import MovementType
from app.modules.product.models import ProductVariant
from app.core.response import PageParams, paginate


# ── SaleReturnService ──────────────────────────────────────────────────────────

class SaleReturnService:

    @staticmethod
    def create(data: SaleReturnCreate, user_id: UUID, db: Session) -> SaleReturn:
        sale = SaleService.get_by_id(data.sale_id, db)

        return_num = data.return_number or f"SRN-{sale.invoice_number}-{uuid.uuid4().hex[:4].upper()}"
        if db.query(SaleReturn).filter(SaleReturn.return_number == return_num).first():
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Sale return number already exists")

        sale_return = SaleReturn(
            return_number=return_num,
            sale_id=sale.id,
            warehouse_id=sale.warehouse_id,
            user_id=user_id,
            status=ReturnStatus.COMPLETED,
            total_refund_amount=Decimal("0.00"),
            reason=data.reason,
            notes=data.notes
        )
        db.add(sale_return)
        db.flush()

        total_refund = Decimal("0.00")
        for item_in in data.items:
            sale_item = db.query(SaleItem).filter(
                SaleItem.id == item_in.sale_item_id,
                SaleItem.sale_id == sale.id
            ).first()

            if not sale_item:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"Sale item {item_in.sale_item_id} not found in Sale")

            if item_in.quantity > sale_item.quantity:
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST,
                    f"Return quantity {item_in.quantity} exceeds sold quantity {sale_item.quantity}"
                )

            line_refund = Decimal(str(item_in.quantity)) * item_in.refund_unit_price
            total_refund += line_refund

            sr_item = SaleReturnItem(
                sale_return_id=sale_return.id,
                sale_item_id=item_in.sale_item_id,
                variant_id=item_in.variant_id,
                quantity=item_in.quantity,
                refund_unit_price=item_in.refund_unit_price,
                total_refund=line_refund
            )
            db.add(sr_item)

            # Restock items to inventory
            stock = StockService.get_or_create_stock(db, sale.warehouse_id, item_in.variant_id)
            stock.quantity += item_in.quantity

            # Audit movement
            movement = StockMovement(
                variant_id=item_in.variant_id,
                warehouse_id=sale.warehouse_id,
                movement_type=MovementType.IN,
                quantity=item_in.quantity,
                reference_type="SALE_RETURN",
                reference_id=sale_return.id,
                notes=f"Sale Return {sale_return.return_number} for Invoice {sale.invoice_number}"
            )
            db.add(movement)

        sale_return.total_refund_amount = total_refund
        sale.status = SaleStatus.REFUNDED
        sale.payment_status = PaymentStatus.REFUNDED

        db.commit()
        db.refresh(sale_return)
        return sale_return

    @staticmethod
    def get_paginated(db: Session, page_params: PageParams):
        query = db.query(SaleReturn).order_by(SaleReturn.created_at.desc())
        return paginate(query, page_params)

    @staticmethod
    def get_by_id(return_id: UUID, db: Session) -> SaleReturn:
        sr = db.query(SaleReturn).filter(SaleReturn.id == return_id).first()
        if not sr:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Sale return not found")
        return sr


# ── PurchaseReturnService ──────────────────────────────────────────────────────

class PurchaseReturnService:

    @staticmethod
    def create(data: PurchaseReturnCreate, user_id: UUID, db: Session) -> PurchaseReturn:
        po = PurchaseOrderService.get_by_id(data.purchase_order_id, db)

        return_num = data.return_number or f"PRN-{po.po_number}-{uuid.uuid4().hex[:4].upper()}"
        if db.query(PurchaseReturn).filter(PurchaseReturn.return_number == return_num).first():
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Purchase return number already exists")

        pr = PurchaseReturn(
            return_number=return_num,
            purchase_order_id=po.id,
            supplier_id=po.supplier_id,
            warehouse_id=po.warehouse_id,
            user_id=user_id,
            status=ReturnStatus.COMPLETED,
            total_refund_amount=Decimal("0.00"),
            reason=data.reason,
            notes=data.notes
        )
        db.add(pr)
        db.flush()

        total_refund = Decimal("0.00")
        for item_in in data.items:
            po_item = db.query(PurchaseOrderItem).filter(
                PurchaseOrderItem.id == item_in.po_item_id,
                PurchaseOrderItem.purchase_order_id == po.id
            ).first()

            if not po_item:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"PO item {item_in.po_item_id} not found in PO")

            # Check stock availability
            stock = db.query(Stock).filter(
                Stock.warehouse_id == po.warehouse_id,
                Stock.variant_id == item_in.variant_id
            ).first()

            available_qty = stock.quantity if stock else 0
            if available_qty < item_in.quantity:
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST,
                    f"Insufficient stock for variant {item_in.variant_id} to return. Required: {item_in.quantity}, Available: {available_qty}"
                )

            line_refund = Decimal(str(item_in.quantity)) * item_in.unit_cost
            total_refund += line_refund

            pr_item = PurchaseReturnItem(
                purchase_return_id=pr.id,
                po_item_id=item_in.po_item_id,
                variant_id=item_in.variant_id,
                quantity=item_in.quantity,
                unit_cost=item_in.unit_cost,
                total_refund=line_refund
            )
            db.add(pr_item)

            # Deduct returned stock from inventory
            stock.quantity -= item_in.quantity

            # Audit movement
            movement = StockMovement(
                variant_id=item_in.variant_id,
                warehouse_id=po.warehouse_id,
                movement_type=MovementType.OUT,
                quantity=-item_in.quantity,
                reference_type="PURCHASE_RETURN",
                reference_id=pr.id,
                notes=f"Purchase Return {pr.return_number} for PO {po.po_number}"
            )
            db.add(movement)

        pr.total_refund_amount = total_refund
        db.commit()
        db.refresh(pr)
        return pr

    @staticmethod
    def get_paginated(db: Session, page_params: PageParams):
        query = db.query(PurchaseReturn).order_by(PurchaseReturn.created_at.desc())
        return paginate(query, page_params)

    @staticmethod
    def get_by_id(return_id: UUID, db: Session) -> PurchaseReturn:
        pr = db.query(PurchaseReturn).filter(PurchaseReturn.id == return_id).first()
        if not pr:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Purchase return not found")
        return pr
