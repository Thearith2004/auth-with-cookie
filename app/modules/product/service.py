"""
Product service — business logic for brands, products, variants, images
"""
from uuid import UUID
from app.core.response import PageParams, paginate
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.modules.product.models import Brand, Product, ProductVariant, ProductImage
from app.modules.product.schema import (
    BrandCreate, BrandUpdate,
    ProductCreate, ProductUpdate,
    ProductVariantCreate, ProductVariantUpdate,
    ProductImageCreate,
)


# ── Brand ──────────────────────────────────────────────────────────────────────

class BrandService:

    @staticmethod
    def create(data: BrandCreate, db: Session) -> Brand:
        if db.query(Brand).filter(Brand.name == data.name).first():
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Brand name already exists")
        brand = Brand(**data.model_dump())
        db.add(brand)
        db.commit()
        db.refresh(brand)
        return brand

    @staticmethod
    def get_all(db: Session) -> list[Brand]:
        return db.query(Brand).all()

    @staticmethod
    def get_by_id(brand_id: UUID, db: Session) -> Brand:
        brand = db.query(Brand).filter(Brand.id == brand_id).first()
        if not brand:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Brand not found")
        return brand

    @staticmethod
    def update(brand_id: UUID, data: BrandUpdate, db: Session) -> Brand:
        brand = BrandService.get_by_id(brand_id, db)
        if data.name is not None and data.name != brand.name:
            if db.query(Brand).filter(Brand.name == data.name, Brand.id != brand_id).first():
                raise HTTPException(status.HTTP_400_BAD_REQUEST, "Brand name already exists")
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(brand, field, value)
        db.commit()
        db.refresh(brand)
        return brand

    @staticmethod
    def delete(brand_id: UUID, db: Session) -> None:
        brand = BrandService.get_by_id(brand_id, db)
        db.delete(brand)
        db.commit()


# ── Product ────────────────────────────────────────────────────────────────────

class ProductService:

    @staticmethod
    def create(data: ProductCreate, db: Session) -> Product:
        product = Product(**data.model_dump())
        db.add(product)
        db.commit()
        db.refresh(product)
        return product

    @staticmethod
    def get_all(db: Session) -> list[Product]:
        return db.query(Product).all()

    @staticmethod
    def get_paginated(db: Session, page_params: PageParams):
        return paginate(db.query(Product).order_by(Product.created_at.desc()), page_params)

    @staticmethod
    def get_by_id(product_id: UUID, db: Session) -> Product:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Product not found")
        return product

    @staticmethod
    def update(product_id: UUID, data: ProductUpdate, db: Session) -> Product:
        product = ProductService.get_by_id(product_id, db)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(product, field, value)
        db.commit()
        db.refresh(product)
        return product

    @staticmethod
    def delete(product_id: UUID, db: Session) -> None:
        product = ProductService.get_by_id(product_id, db)
        db.delete(product)
        db.commit()


# ── ProductVariant ─────────────────────────────────────────────────────────────

class ProductVariantService:

    @staticmethod
    def create(product_id: UUID, data: ProductVariantCreate, db: Session) -> ProductVariant:
        ProductService.get_by_id(product_id, db)

        if data.sku and db.query(ProductVariant).filter(ProductVariant.sku == data.sku).first():
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "SKU already exists")

        variant = ProductVariant(product_id=product_id, **data.model_dump())
        db.add(variant)
        db.commit()
        db.refresh(variant)
        return variant

    @staticmethod
    def get_by_product(product_id: UUID, db: Session) -> list[ProductVariant]:
        ProductService.get_by_id(product_id, db)
        return db.query(ProductVariant).filter(ProductVariant.product_id == product_id).all()

    @staticmethod
    def get_by_id(product_id: UUID, variant_id: UUID, db: Session) -> ProductVariant:
        variant = db.query(ProductVariant).filter(
            ProductVariant.id == variant_id,
            ProductVariant.product_id == product_id
        ).first()
        if not variant:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Variant not found")
        return variant

    @staticmethod
    def update(product_id: UUID, variant_id: UUID, data: ProductVariantUpdate, db: Session) -> ProductVariant:
        variant = ProductVariantService.get_by_id(product_id, variant_id, db)
        if data.sku is not None and data.sku != variant.sku:
            if db.query(ProductVariant).filter(
                ProductVariant.sku == data.sku,
                ProductVariant.id != variant_id
            ).first():
                raise HTTPException(status.HTTP_400_BAD_REQUEST, "SKU already exists")
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(variant, field, value)
        db.commit()
        db.refresh(variant)
        return variant

    @staticmethod
    def delete(product_id: UUID, variant_id: UUID, db: Session) -> None:
        variant = ProductVariantService.get_by_id(product_id, variant_id, db)
        db.delete(variant)
        db.commit()


# ── ProductImage ───────────────────────────────────────────────────────────────

class ProductImageService:

    @staticmethod
    def add(product_id: UUID, data: ProductImageCreate, db: Session) -> ProductImage:
        ProductService.get_by_id(product_id, db)

        if data.is_primary:
            db.query(ProductImage).filter(
                ProductImage.product_id == product_id,
                ProductImage.is_primary.is_(True)
            ).update({"is_primary": False})

        image = ProductImage(product_id=product_id, **data.model_dump())
        db.add(image)
        db.commit()
        db.refresh(image)
        return image

    @staticmethod
    def get_by_product(product_id: UUID, db: Session) -> list[ProductImage]:
        ProductService.get_by_id(product_id, db)
        return db.query(ProductImage).filter(
            ProductImage.product_id == product_id
        ).order_by(ProductImage.sort_order).all()

    @staticmethod
    def delete(product_id: UUID, image_id: UUID, db: Session) -> None:
        image = db.query(ProductImage).filter(
            ProductImage.id == image_id,
            ProductImage.product_id == product_id
        ).first()
        if not image:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Image not found")
        db.delete(image)
        db.commit()
