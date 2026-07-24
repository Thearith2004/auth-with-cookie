"""
Category routes
"""
from uuid import UUID
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.modules.category.schema import CategoryCreate, CategoryUpdate, CategoryResponse
from app.modules.category.service import CategoryService
from app.modules.auth.dependencies import get_current_user, get_current_admin

router = APIRouter(prefix="/api/categories", tags=["categories"])


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    category_data: CategoryCreate,
    current_admin=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create a new category (Admin only)"""
    return CategoryService.create_category(category_data, db)


@router.get("", response_model=list[CategoryResponse])
def get_categories(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retrieve all categories (Authenticated users)"""
    return CategoryService.get_categories(db)


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(
    category_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retrieve a single category by ID (Authenticated users)"""
    return CategoryService.get_category_by_id(category_id, db)


@router.put("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: UUID,
    update_data: CategoryUpdate,
    current_admin=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update a category by ID (Admin only)"""
    return CategoryService.update_category(category_id, update_data, db)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    category_id: UUID,
    current_admin=Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete a category by ID (Admin only)"""
    CategoryService.delete_category(category_id, db)
    return None
