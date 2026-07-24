"""
Product, Brand, Variant & Image Seeder
"""
from decimal import Decimal
from sqlalchemy.orm import Session
from app.modules.product.models import Brand, Product, ProductVariant, ProductImage
from app.modules.category.model import Category


class ProductSeeder:
    @staticmethod
    def run(db: Session):
        print("  ▶ Seeding Brands, Products, Variants & Images...")

        # 1. Brands
        brands_data = [
            {"name": "Apple", "description": "Premium electronics and gadgets", "logo_url": "https://example.com/apple.png"},
            {"name": "Nike", "description": "Athletic footwear and apparel", "logo_url": "https://example.com/nike.png"},
        ]

        created_brands = {}
        for b_data in brands_data:
            brand = db.query(Brand).filter(Brand.name == b_data["name"]).first()
            if not brand:
                brand = Brand(**b_data)
                db.add(brand)
                db.commit()
                db.refresh(brand)
            created_brands[b_data["name"]] = brand.id

        electronics = db.query(Category).filter(Category.name == "Electronics").first()
        apparel = db.query(Category).filter(Category.name == "Apparel").first()

        # 2. Products
        products_data = [
            {
                "name": "Wireless Pro Headphones",
                "description": "High-fidelity noise canceling headphones",
                "base_price": Decimal("199.99"),
                "category_id": electronics.id if electronics else None,
                "brand_id": created_brands.get("Apple"),
                "variants": [
                    {"name": "Matte Black", "sku": "SKU-HEAD-BLK", "price": Decimal("199.99"), "stock": 50},
                    {"name": "Silver White", "sku": "SKU-HEAD-SLV", "price": Decimal("209.99"), "stock": 30},
                ],
                "images": [
                    {"url": "https://example.com/headphones-black.jpg", "alt_text": "Matte Black Headphones", "is_primary": True, "sort_order": 1},
                    {"url": "https://example.com/headphones-side.jpg", "alt_text": "Side view", "is_primary": False, "sort_order": 2},
                ]
            },
            {
                "name": "Air Zoom Running Shoes",
                "description": "Lightweight responsive running sneakers",
                "base_price": Decimal("129.99"),
                "category_id": apparel.id if apparel else None,
                "brand_id": created_brands.get("Nike"),
                "variants": [
                    {"name": "Size 10 - Blue", "sku": "SKU-SHOE-BLU-10", "price": Decimal("129.99"), "stock": 40},
                    {"name": "Size 11 - Blue", "sku": "SKU-SHOE-BLU-11", "price": Decimal("129.99"), "stock": 25},
                ],
                "images": [
                    {"url": "https://example.com/shoe-blue.jpg", "alt_text": "Blue Running Shoes", "is_primary": True, "sort_order": 1},
                ]
            }
        ]

        for p_data in products_data:
            variants_data = p_data.pop("variants")
            images_data = p_data.pop("images")

            product = db.query(Product).filter(Product.name == p_data["name"]).first()
            if not product:
                product = Product(**p_data)
                db.add(product)
                db.commit()
                db.refresh(product)

                for v_data in variants_data:
                    variant = ProductVariant(product_id=product.id, **v_data)
                    db.add(variant)

                for img_data in images_data:
                    img = ProductImage(product_id=product.id, **img_data)
                    db.add(img)

        db.commit()
        print("    ✓ Products, Variants, & Images seeded successfully")
