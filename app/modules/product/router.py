"""
Product routes — brands, products, variants, images
"""
from uuid import UUID
from fastapi import APIRouter, Depends, status
from app.core.response import ApiResponse, PageParams, success_response
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.modules.auth.dependencies import get_current_user, get_current_admin
from app.modules.product.schema import (
    BrandCreate, BrandUpdate, BrandResponse,
    ProductCreate, ProductUpdate, ProductResponse, ProductListResponse,
    ProductVariantCreate, ProductVariantUpdate, ProductVariantResponse,
    ProductImageCreate, ProductImageResponse,
)
from app.modules.product.service import (
    BrandService, ProductService, ProductVariantService, ProductImageService,
)

router = APIRouter(tags=["products"])


# ── Brands ─────────────────────────────────────────────────────────────────────

@router.post("/api/brands", response_model=BrandResponse, status_code=status.HTTP_201_CREATED)
def create_brand(data: BrandCreate, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Create a brand (Admin only)"""
    return BrandService.create(data, db)


@router.get("/api/brands", response_model=list[BrandResponse])
def list_brands(_=Depends(get_current_user), db: Session = Depends(get_db)):
    """List all brands"""
    return BrandService.get_all(db)


@router.get("/api/brands/{brand_id}", response_model=BrandResponse)
def get_brand(brand_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """Get a brand by ID"""
    return BrandService.get_by_id(brand_id, db)


@router.put("/api/brands/{brand_id}", response_model=BrandResponse)
def update_brand(brand_id: UUID, data: BrandUpdate, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Update a brand (Admin only)"""
    return BrandService.update(brand_id, data, db)


@router.delete("/api/brands/{brand_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_brand(brand_id: UUID, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Delete a brand (Admin only)"""
    BrandService.delete(brand_id, db)


# ── Products ───────────────────────────────────────────────────────────────────

@router.post("/api/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(data: ProductCreate, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Create a product (Admin only)"""
    return ProductService.create(data, db)


@router.get("/api/products", response_model=ApiResponse[list[ProductListResponse]])
def list_products(
    page_params: PageParams = Depends(),
    _=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List paginated products with metadata envelope"""
    items, meta = ProductService.get_paginated(db, page_params)
    data = [ProductListResponse.model_validate(item) for item in items]
    return success_response("Products retrieved successfully", data=data, meta=meta)


@router.get("/api/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """Get a product with variants and images"""
    return ProductService.get_by_id(product_id, db)


@router.put("/api/products/{product_id}", response_model=ProductResponse)
def update_product(product_id: UUID, data: ProductUpdate, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Update a product (Admin only)"""
    return ProductService.update(product_id, data, db)


@router.delete("/api/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: UUID, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Delete a product (Admin only)"""
    ProductService.delete(product_id, db)


# ── Product Variants ───────────────────────────────────────────────────────────

@router.post("/api/products/{product_id}/variants", response_model=ProductVariantResponse, status_code=status.HTTP_201_CREATED)
def create_variant(product_id: UUID, data: ProductVariantCreate, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Add a variant to a product (Admin only)"""
    return ProductVariantService.create(product_id, data, db)


@router.get("/api/products/{product_id}/variants", response_model=list[ProductVariantResponse])
def list_variants(product_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """List all variants for a product"""
    return ProductVariantService.get_by_product(product_id, db)


@router.put("/api/products/{product_id}/variants/{variant_id}", response_model=ProductVariantResponse)
def update_variant(product_id: UUID, variant_id: UUID, data: ProductVariantUpdate, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Update a product variant (Admin only)"""
    return ProductVariantService.update(product_id, variant_id, data, db)


@router.delete("/api/products/{product_id}/variants/{variant_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_variant(product_id: UUID, variant_id: UUID, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Delete a product variant (Admin only)"""
    ProductVariantService.delete(product_id, variant_id, db)


# ── Product Images ─────────────────────────────────────────────────────────────

@router.post("/api/products/{product_id}/images", response_model=ProductImageResponse, status_code=status.HTTP_201_CREATED)
def add_image(product_id: UUID, data: ProductImageCreate, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Add an image to a product (Admin only)"""
    return ProductImageService.add(product_id, data, db)


@router.get("/api/products/{product_id}/images", response_model=list[ProductImageResponse])
def list_images(product_id: UUID, _=Depends(get_current_user), db: Session = Depends(get_db)):
    """List all images for a product"""
    return ProductImageService.get_by_product(product_id, db)


@router.delete("/api/products/{product_id}/images/{image_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_image(product_id: UUID, image_id: UUID, _=Depends(get_current_admin), db: Session = Depends(get_db)):
    """Delete a product image (Admin only)"""
    ProductImageService.delete(product_id, image_id, db)
