"""
SaleItem database model
"""
import uuid
from sqlalchemy import Column, Integer, ForeignKey, Numeric, UUID
from sqlalchemy.orm import relationship
from app.core.database import Base


class SaleItem(Base):
    """Line item for a sale transaction"""
    __tablename__ = "sale_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sale_id = Column(UUID(as_uuid=True), ForeignKey("sales.id", ondelete="CASCADE"), nullable=False)
    variant_id = Column(UUID(as_uuid=True), ForeignKey("product_variants.id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    discount = Column(Numeric(10, 2), default=0.00, nullable=False)
    total_price = Column(Numeric(10, 2), nullable=False)

    sale = relationship("Sale", back_populates="items")
    variant = relationship("ProductVariant")

    def __repr__(self):
        return f"<SaleItem(id={self.id}, sale_id={self.sale_id}, variant_id={self.variant_id}, qty={self.quantity})>"
