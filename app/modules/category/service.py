"""
Category service — business logic (replaces CategoryController)
"""
from uuid import UUID
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.modules.category.model import Category
from app.modules.category.schema import CategoryCreate, CategoryUpdate


class CategoryService:
    """Handle Category operations"""

    @staticmethod
    def create_category(category_data: CategoryCreate, db: Session) -> Category:
        """Create a new category and handle name uniqueness constraint"""
        existing = db.query(Category).filter(Category.name == category_data.name).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category name already exists"
            )

        category = Category(
            name=category_data.name,
            description=category_data.description,
            is_active=category_data.is_active if category_data.is_active is not None else True
        )
        db.add(category)
        db.commit()
        db.refresh(category)
        return category

    @staticmethod
    def get_categories(db: Session) -> list[Category]:
        """Retrieve all categories"""
        return db.query(Category).all()

    @staticmethod
    def get_category_by_id(category_id: UUID, db: Session) -> Category:
        """Retrieve a single category by ID, or raise 404"""
        category = db.query(Category).filter(Category.id == category_id).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )
        return category

    @staticmethod
    def update_category(category_id: UUID, update_data: CategoryUpdate, db: Session) -> Category:
        """Perform partial update of a category and handle name uniqueness"""
        category = CategoryService.get_category_by_id(category_id, db)

        if update_data.name is not None:
            existing = db.query(Category).filter(
                Category.name == update_data.name,
                Category.id != category_id
            ).first()
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Category name already exists"
                )
            category.name = update_data.name

        if update_data.description is not None:
            category.description = update_data.description

        if update_data.is_active is not None:
            category.is_active = update_data.is_active

        db.commit()
        db.refresh(category)
        return category

    @staticmethod
    def delete_category(category_id: UUID, db: Session) -> None:
        """Delete a category from the database"""
        category = CategoryService.get_category_by_id(category_id, db)
        db.delete(category)
        db.commit()
