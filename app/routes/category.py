"""
Category routes
"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryResponse
from app.controllers.category_controller import CategoryController
from app.dependencies.auth import get_current_user, get_current_admin

router = APIRouter(prefix="/api/categories", tags=["categories"])


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    category_data: CategoryCreate,
    current_admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Create a new category (Admin only)"""
    category = CategoryController.create_category(category_data, db)
    return CategoryResponse.from_orm(category)


@router.get("", response_model=list[CategoryResponse])
def get_categories(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retrieve all categories (Authenticated users)"""
    categories = CategoryController.get_categories(db)
    return [CategoryResponse.from_orm(c) for c in categories]


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(
    category_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retrieve a single category by ID (Authenticated users)"""
    category = CategoryController.get_category_by_id(category_id, db)
    return CategoryResponse.from_orm(category)


@router.put("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int,
    update_data: CategoryUpdate,
    current_admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update a category by ID (Admin only)"""
    category = CategoryController.update_category(category_id, update_data, db)
    return CategoryResponse.from_orm(category)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    category_id: int,
    current_admin = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete a category by ID (Admin only)"""
    CategoryController.delete_category(category_id, db)
    return None
