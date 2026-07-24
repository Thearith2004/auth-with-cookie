"""
Category Seeder
"""
from sqlalchemy.orm import Session
from app.modules.category.model import Category


class CategorySeeder:
    @staticmethod
    def run(db: Session):
        print("  ▶ Seeding Categories...")

        categories_data = [
            {"name": "Electronics", "description": "Gadgets, devices, and accessories"},
            {"name": "Apparel", "description": "Clothing, shoes, and fashion items"},
            {"name": "Beverages", "description": "Drinks, coffee, tea, and juices"},
            {"name": "Office Supplies", "description": "Stationery, paper, and desk equipment"},
        ]

        for cat_data in categories_data:
            existing = db.query(Category).filter(Category.name == cat_data["name"]).first()
            if not existing:
                cat = Category(**cat_data)
                db.add(cat)

        db.commit()
        print("    ✓ Categories seeded successfully")
