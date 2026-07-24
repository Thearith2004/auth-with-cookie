"""
Payment Methods & Sales Seeder
"""
from decimal import Decimal
from sqlalchemy.orm import Session
from app.modules.sale.models import PaymentMethod, Sale, SaleItem, Payment, Receipt
from app.modules.sale.enums import SaleStatus, PaymentStatus
from app.modules.inventory.models import Warehouse, Stock, StockMovement
from app.modules.inventory.enums import MovementType
from app.modules.product.models import ProductVariant
from app.modules.auth.models import User


class SaleSeeder:
    @staticmethod
    def run(db: Session):
        print("  ▶ Seeding Payment Methods & Sales Transactions...")

        # 1. Payment Methods
        methods_data = [
            {"code": "CASH", "name": "Cash"},
            {"code": "CARD", "name": "Credit / Debit Card"},
            {"code": "KHQR", "name": "ABA KHQR"},
            {"code": "WING", "name": "Wing Bank"},
        ]

        created_methods = {}
        for pm_data in methods_data:
            pm = db.query(PaymentMethod).filter(PaymentMethod.code == pm_data["code"]).first()
            if not pm:
                pm = PaymentMethod(**pm_data)
                db.add(pm)
                db.commit()
                db.refresh(pm)
            created_methods[pm.code] = pm

        # 2. Sample Sale Transaction
        warehouse = db.query(Warehouse).first()
        user = db.query(User).filter(User.email == "admin@gmail.com").first()
        variant = db.query(ProductVariant).first()

        if not (warehouse and user and variant):
            print("    ⚠️ Skipping SaleSeeder (missing dependencies)")
            return

        sale = db.query(Sale).filter(Sale.invoice_number == "INV-DEMO-001").first()
        if not sale:
            unit_price = Decimal("199.99")
            qty = 1
            subtotal = Decimal("199.99")
            discount = Decimal("10.00")
            total = subtotal - discount

            sale = Sale(
                invoice_number="INV-DEMO-001",
                warehouse_id=warehouse.id,
                user_id=user.id,
                customer_name="Walk-in Customer",
                status=SaleStatus.COMPLETED,
                payment_status=PaymentStatus.PAID,
                subtotal=subtotal,
                discount=discount,
                tax=Decimal("0.00"),
                total_amount=total,
                paid_amount=Decimal("200.00"),
                change_amount=Decimal("10.01"),
                notes="POS Demo Sale"
            )
            db.add(sale)
            db.flush()

            sale_item = SaleItem(
                sale_id=sale.id,
                variant_id=variant.id,
                quantity=qty,
                unit_price=unit_price,
                discount=discount,
                total_price=total
            )
            db.add(sale_item)

            cash_pm = created_methods.get("CASH")
            if cash_pm:
                payment = Payment(
                    sale_id=sale.id,
                    payment_method_id=cash_pm.id,
                    amount=Decimal("200.00"),
                    transaction_reference="CASH-001",
                    status="SUCCESS"
                )
                db.add(payment)

            receipt = Receipt(
                receipt_number=f"RCP-{sale.invoice_number}",
                sale_id=sale.id,
                receipt_data=f"Receipt for INV-DEMO-001 | Total: ${total}"
            )
            db.add(receipt)

            # Deduct stock & log movement
            stock = db.query(Stock).filter(
                Stock.warehouse_id == warehouse.id,
                Stock.variant_id == variant.id
            ).first()
            if stock:
                stock.quantity -= qty

            mv = StockMovement(
                variant_id=variant.id,
                warehouse_id=warehouse.id,
                movement_type=MovementType.OUT,
                quantity=-qty,
                reference_type="SALE",
                reference_id=sale.id,
                notes=f"POS Sale Invoice {sale.invoice_number}"
            )
            db.add(mv)

        db.commit()
        print("    ✓ Payment Methods & Sales Transactions seeded successfully")
