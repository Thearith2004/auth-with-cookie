"""
StockAdjustmentItem database model
"""
import uuid
from sqlalchemy import Column, Integer, ForeignKey, UUID
from sqlalchemy.orm import relationship
from app.core.database import Base


class StockAdjustmentItem(Base):
    """Line item for a stock adjustment"""
    __tablename__ = "stock_adjustment_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    adjustment_id = Column(UUID(as_uuid=True), ForeignKey("stock_adjustments.id", ondelete="CASCADE"), nullable=False)
    variant_id = Column(UUID(as_uuid=True), ForeignKey("product_variants.id"), nullable=False)
    old_quantity = Column(Integer, nullable=False)
    new_quantity = Column(Integer, nullable=False)

    adjustment = relationship("StockAdjustment", back_populates="items")
    variant = relationship("ProductVariant")

    def __repr__(self):
        return f"<StockAdjustmentItem(id={self.id}, variant_id={self.variant_id}, old={self.old_quantity}, new={self.new_quantity})>"
