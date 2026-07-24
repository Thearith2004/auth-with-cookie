"""
Main Database Seeder orchestrator
"""
from sqlalchemy.orm import Session
from app.core.database import SessionLocal, create_tables
from app.seeders.user_seeder import UserSeeder
from app.seeders.category_seeder import CategorySeeder
from app.seeders.supplier_seeder import SupplierSeeder
from app.seeders.customer_seeder import CustomerSeeder
from app.seeders.product_seeder import ProductSeeder
from app.seeders.warehouse_seeder import WarehouseSeeder
from app.seeders.employee_seeder import EmployeeSeeder
from app.seeders.purchase_seeder import PurchaseSeeder
from app.seeders.sale_seeder import SaleSeeder
from app.seeders.returns_seeder import ReturnsSeeder


class DatabaseSeeder:
    @staticmethod
    def run_all():
        """Run all seeders in logical order"""
        db: Session = SessionLocal()
        try:
            print("🌱 Starting database seeding...\n")
            create_tables()

            UserSeeder.run(db)
            CategorySeeder.run(db)
            SupplierSeeder.run(db)
            CustomerSeeder.run(db)
            ProductSeeder.run(db)
            WarehouseSeeder.run(db)
            EmployeeSeeder.run(db)
            PurchaseSeeder.run(db)
            SaleSeeder.run(db)
            ReturnsSeeder.run(db)

            print("\n✓ All database seeders completed successfully!")
        except Exception as e:
            print(f"\n✗ Seeding failed: {str(e)}")
            db.rollback()
        finally:
            db.close()


if __name__ == "__main__":
    DatabaseSeeder.run_all()
