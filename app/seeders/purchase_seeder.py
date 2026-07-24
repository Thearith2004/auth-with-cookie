"""
Purchase Order & Goods Receipt Seeder
"""
from decimal import Decimal
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.modules.purchase.models import PurchaseOrder, PurchaseOrderItem, GoodsReceipt, GoodsReceiptItem
from app.modules.purchase.enums import POStatus
from app.modules.supplier.models import Supplier
from app.modules.inventory.models import Warehouse, Stock, StockMovement
from app.modules.inventory.enums import MovementType
from app.modules.product.models import ProductVariant
from app.modules.auth.models import User


class PurchaseSeeder:
    @staticmethod
    def run(db: Session):
        print("  ▶ Seeding Purchase Orders & Goods Receipts...")

        supplier = db.query(Supplier).first()
        warehouse = db.query(Warehouse).first()
        user = db.query(User).filter(User.email == "admin@gmail.com").first()
        variant = db.query(ProductVariant).first()

        if not (supplier and warehouse and user and variant):
            print("    ⚠️ Skipping PurchaseSeeder (missing dependencies)")
            return

        po = db.query(PurchaseOrder).filter(PurchaseOrder.po_number == "PO-2026-001").first()
        if not po:
            unit_cost = Decimal("150.00")
            qty_ordered = 20
            total_cost = Decimal(str(qty_ordered)) * unit_cost

            po = PurchaseOrder(
                po_number="PO-2026-001",
                supplier_id=supplier.id,
                warehouse_id=warehouse.id,
                user_id=user.id,
                status=POStatus.RECEIVED,
                expected_delivery_date=datetime.utcnow() + timedelta(days=5),
                total_amount=total_cost,
                notes="Initial inventory replenishment order"
            )
            db.add(po)
            db.flush()

            po_item = PurchaseOrderItem(
                purchase_order_id=po.id,
                variant_id=variant.id,
                quantity_ordered=qty_ordered,
                quantity_received=qty_ordered,
                unit_cost=unit_cost,
                total_cost=total_cost
            )
            db.add(po_item)
            db.flush()

            gr = GoodsReceipt(
                gr_number="GR-2026-001",
                purchase_order_id=po.id,
                warehouse_id=warehouse.id,
                received_by_user_id=user.id,
                notes="Received all items in good condition"
            )
            db.add(gr)
            db.flush()

            gr_item = GoodsReceiptItem(
                goods_receipt_id=gr.id,
                po_item_id=po_item.id,
                variant_id=variant.id,
                quantity_received=qty_ordered
            )
            db.add(gr_item)

            # Update stock and log movement
            stock = db.query(Stock).filter(
                Stock.warehouse_id == warehouse.id,
                Stock.variant_id == variant.id
            ).first()
            if stock:
                stock.quantity += qty_ordered

            mv = StockMovement(
                variant_id=variant.id,
                warehouse_id=warehouse.id,
                movement_type=MovementType.IN,
                quantity=qty_ordered,
                reference_type="GOODS_RECEIPT",
                reference_id=gr.id,
                notes=f"Goods Receipt {gr.gr_number} for PO {po.po_number}"
            )
            db.add(mv)

        db.commit()
        print("    ✓ Purchase Orders & Goods Receipts seeded successfully")
