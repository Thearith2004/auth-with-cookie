"""
Category database model
"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from datetime import datetime
from app.models.user import Base


class Category(Base):
    """Category model for database"""
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, index=True, nullable=False)
    description = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Category(id={self.id}, name={self.name})>"
