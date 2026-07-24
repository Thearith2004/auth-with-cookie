"""
ProductVariant model
"""
import uuid
from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Numeric, UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class ProductVariant(Base):
    """Product variant model (e.g. size, color, SKU)"""
    __tablename__ = "product_variants"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)       # e.g. "Red / XL"
    sku = Column(String(100), unique=True, index=True, nullable=True)
    price = Column(Numeric(10, 2), nullable=True)    # override base_price if set
    stock = Column(Integer, default=0, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    product = relationship("Product", back_populates="variants")

    def __repr__(self):
        return f"<ProductVariant(id={self.id}, sku={self.sku})>"
