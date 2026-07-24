"""
Purchase service — business logic for purchase orders and goods receipts
"""
from decimal import Decimal
from typing import Optional
from uuid import UUID
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.modules.purchase.models import (
    PurchaseOrder, PurchaseOrderItem,
    GoodsReceipt, GoodsReceiptItem
)
from app.modules.purchase.enums import POStatus
from app.modules.purchase.schema import (
    PurchaseOrderCreate, PurchaseOrderUpdate,
    GoodsReceiptCreate
)
from app.modules.supplier.service import SupplierService
from app.modules.inventory.service import WarehouseService, StockService
from app.modules.inventory.models import StockMovement
from app.modules.inventory.enums import MovementType
from app.modules.product.models import ProductVariant


# ── PurchaseOrderService ───────────────────────────────────────────────────────

class PurchaseOrderService:

    @staticmethod
    def create(data: PurchaseOrderCreate, user_id: UUID, db: Session) -> PurchaseOrder:
        if db.query(PurchaseOrder).filter(PurchaseOrder.po_number == data.po_number).first():
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "PO number already exists")

        SupplierService.get_by_id(data.supplier_id, db)
        WarehouseService.get_by_id(data.warehouse_id, db)

        po = PurchaseOrder(
            po_number=data.po_number,
            supplier_id=data.supplier_id,
            warehouse_id=data.warehouse_id,
            user_id=user_id,
            status=POStatus.ORDERED,
            expected_delivery_date=data.expected_delivery_date,
            notes=data.notes,
            total_amount=Decimal("0.00")
        )
        db.add(po)
        db.flush()

        total_amount = Decimal("0.00")
        for item_in in data.items:
            variant = db.query(ProductVariant).filter(ProductVariant.id == item_in.variant_id).first()
            if not variant:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"Product variant {item_in.variant_id} not found")

            item_total = Decimal(str(item_in.quantity_ordered)) * item_in.unit_cost
            total_amount += item_total

            po_item = PurchaseOrderItem(
                purchase_order_id=po.id,
                variant_id=item_in.variant_id,
                quantity_ordered=item_in.quantity_ordered,
                unit_cost=item_in.unit_cost,
                total_cost=item_total
            )
            db.add(po_item)

        po.total_amount = total_amount
        db.commit()
        db.refresh(po)
        return po

    @staticmethod
    def get_all(db: Session) -> list[PurchaseOrder]:
        return db.query(PurchaseOrder).all()

    @staticmethod
    def get_by_id(po_id: UUID, db: Session) -> PurchaseOrder:
        po = db.query(PurchaseOrder).filter(PurchaseOrder.id == po_id).first()
        if not po:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Purchase Order not found")
        return po

    @staticmethod
    def update(po_id: UUID, data: PurchaseOrderUpdate, db: Session) -> PurchaseOrder:
        po = PurchaseOrderService.get_by_id(po_id, db)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(po, field, value)
        db.commit()
        db.refresh(po)
        return po


# ── GoodsReceiptService ────────────────────────────────────────────────────────

class GoodsReceiptService:

    @staticmethod
    def create(data: GoodsReceiptCreate, user_id: UUID, db: Session) -> GoodsReceipt:
        po = PurchaseOrderService.get_by_id(data.purchase_order_id, db)

        if po.status in (POStatus.RECEIVED, POStatus.CANCELLED):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Cannot receive goods for PO with status {po.status.value}")

        if db.query(GoodsReceipt).filter(GoodsReceipt.gr_number == data.gr_number).first():
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Goods Receipt number already exists")

        gr = GoodsReceipt(
            gr_number=data.gr_number,
            purchase_order_id=po.id,
            warehouse_id=po.warehouse_id,
            received_by_user_id=user_id,
            notes=data.notes
        )
        db.add(gr)
        db.flush()

        for item_in in data.items:
            po_item = db.query(PurchaseOrderItem).filter(
                PurchaseOrderItem.id == item_in.po_item_id,
                PurchaseOrderItem.purchase_order_id == po.id
            ).first()

            if not po_item:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"PO Item {item_in.po_item_id} not found in PO")

            # Update PO item received quantity
            po_item.quantity_received += item_in.quantity_received

            # Update Stock
            stock = StockService.get_or_create_stock(db, po.warehouse_id, item_in.variant_id)
            stock.quantity += item_in.quantity_received

            # Create GoodsReceiptItem
            gr_item = GoodsReceiptItem(
                goods_receipt_id=gr.id,
                po_item_id=item_in.po_item_id,
                variant_id=item_in.variant_id,
                quantity_received=item_in.quantity_received
            )
            db.add(gr_item)

            # Record StockMovement (IN)
            movement = StockMovement(
                variant_id=item_in.variant_id,
                warehouse_id=po.warehouse_id,
                movement_type=MovementType.IN,
                quantity=item_in.quantity_received,
                reference_type="GOODS_RECEIPT",
                reference_id=gr.id,
                notes=f"Goods Receipt {gr.gr_number} for PO {po.po_number}"
            )
            db.add(movement)

        # Update PO status
        all_received = all(item.quantity_received >= item.quantity_ordered for item in po.items)
        if all_received:
            po.status = POStatus.RECEIVED
        else:
            po.status = POStatus.PARTIALLY_RECEIVED

        db.commit()
        db.refresh(gr)
        return gr

    @staticmethod
    def get_all(db: Session) -> list[GoodsReceipt]:
        return db.query(GoodsReceipt).all()

    @staticmethod
    def get_by_id(gr_id: UUID, db: Session) -> GoodsReceipt:
        gr = db.query(GoodsReceipt).filter(GoodsReceipt.id == gr_id).first()
        if not gr:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Goods Receipt not found")
        return gr
