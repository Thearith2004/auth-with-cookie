"""
Warehouse & Stock Seeder
"""
from sqlalchemy.orm import Session
from app.modules.inventory.models import Warehouse, Stock
from app.modules.product.models import ProductVariant


class WarehouseSeeder:
    @staticmethod
    def run(db: Session):
        print("  ▶ Seeding Warehouses & Initial Stock...")

        warehouses_data = [
            {"code": "WH-MAIN", "name": "Central Distribution Warehouse", "address": "500 Logistics Way, Chicago, IL"},
            {"code": "WH-TOWN", "name": "Downtown Retail Store", "address": "12 Market Street, Chicago, IL"},
        ]

        created_warehouses = []
        for w_data in warehouses_data:
            wh = db.query(Warehouse).filter(Warehouse.code == w_data["code"]).first()
            if not wh:
                wh = Warehouse(**w_data)
                db.add(wh)
                db.commit()
                db.refresh(wh)
            created_warehouses.append(wh)

        # Seed initial stocks for all variants across warehouses
        variants = db.query(ProductVariant).all()
        for wh in created_warehouses:
            for variant in variants:
                stock = db.query(Stock).filter(
                    Stock.warehouse_id == wh.id,
                    Stock.variant_id == variant.id
                ).first()
                if not stock:
                    initial_qty = 50 if wh.code == "WH-MAIN" else 15
                    stock = Stock(warehouse_id=wh.id, variant_id=variant.id, quantity=initial_qty)
                    db.add(stock)

        db.commit()
        print("    ✓ Warehouses & Initial Stock seeded successfully")
