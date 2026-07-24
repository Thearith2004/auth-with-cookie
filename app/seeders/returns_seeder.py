"""
Returns Seeder (Sale Returns & Purchase Returns)
"""
from decimal import Decimal
from sqlalchemy.orm import Session
from app.modules.returns.models import SaleReturn, SaleReturnItem, PurchaseReturn, PurchaseReturnItem
from app.modules.returns.enums import ReturnStatus
from app.modules.sale.models import Sale, SaleItem
from app.modules.purchase.models import PurchaseOrder, PurchaseOrderItem
from app.modules.inventory.models import Stock, StockMovement
from app.modules.inventory.enums import MovementType
from app.modules.auth.models import User


class ReturnsSeeder:
    @staticmethod
    def run(db: Session):
        print("  ▶ Seeding Sale Returns & Purchase Returns...")

        user = db.query(User).filter(User.email == "admin@gmail.com").first()
        sale = db.query(Sale).first()
        po = db.query(PurchaseOrder).first()

        if not (user and sale and po):
            print("    ⚠️ Skipping ReturnsSeeder (missing dependencies)")
            return

        # 1. Sale Return Demo
        sr = db.query(SaleReturn).filter(SaleReturn.return_number == "SRN-DEMO-001").first()
        if not sr and sale.items:
            sale_item = sale.items[0]
            qty_return = 1
            refund_price = sale_item.unit_price

            sr = SaleReturn(
                return_number="SRN-DEMO-001",
                sale_id=sale.id,
                warehouse_id=sale.warehouse_id,
                user_id=user.id,
                status=ReturnStatus.COMPLETED,
                total_refund_amount=refund_price,
                reason="Customer changed mind",
                notes="Restocked item to store inventory"
            )
            db.add(sr)
            db.flush()

            sr_item = SaleReturnItem(
                sale_return_id=sr.id,
                sale_item_id=sale_item.id,
                variant_id=sale_item.variant_id,
                quantity=qty_return,
                refund_unit_price=refund_price,
                total_refund=refund_price
            )
            db.add(sr_item)

            # Restock
            stock = db.query(Stock).filter(
                Stock.warehouse_id == sale.warehouse_id,
                Stock.variant_id == sale_item.variant_id
            ).first()
            if stock:
                stock.quantity += qty_return

            mv = StockMovement(
                variant_id=sale_item.variant_id,
                warehouse_id=sale.warehouse_id,
                movement_type=MovementType.IN,
                quantity=qty_return,
                reference_type="SALE_RETURN",
                reference_id=sr.id,
                notes=f"Sale Return {sr.return_number}"
            )
            db.add(mv)

        # 2. Purchase Return Demo
        pr = db.query(PurchaseReturn).filter(PurchaseReturn.return_number == "PRN-DEMO-001").first()
        if not pr and po.items:
            po_item = po.items[0]
            qty_return = 1
            unit_cost = po_item.unit_cost

            pr = PurchaseReturn(
                return_number="PRN-DEMO-001",
                purchase_order_id=po.id,
                supplier_id=po.supplier_id,
                warehouse_id=po.warehouse_id,
                user_id=user.id,
                status=ReturnStatus.COMPLETED,
                total_refund_amount=unit_cost,
                reason="Defective box packaging",
                notes="Returned to supplier"
            )
            db.add(pr)
            db.flush()

            pr_item = PurchaseReturnItem(
                purchase_return_id=pr.id,
                po_item_id=po_item.id,
                variant_id=po_item.variant_id,
                quantity=qty_return,
                unit_cost=unit_cost,
                total_refund=unit_cost
            )
            db.add(pr_item)

            # Deduct returned stock
            stock = db.query(Stock).filter(
                Stock.warehouse_id == po.warehouse_id,
                Stock.variant_id == po_item.variant_id
            ).first()
            if stock:
                stock.quantity -= qty_return

            mv = StockMovement(
                variant_id=po_item.variant_id,
                warehouse_id=po.warehouse_id,
                movement_type=MovementType.OUT,
                quantity=-qty_return,
                reference_type="PURCHASE_RETURN",
                reference_id=pr.id,
                notes=f"Purchase Return {pr.return_number}"
            )
            db.add(mv)

        db.commit()
        print("    ✓ Sale Returns & Purchase Returns seeded successfully")
