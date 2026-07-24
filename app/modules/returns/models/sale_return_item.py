"""
SaleReturnItem database model
"""
import uuid
from sqlalchemy import Column, Integer, ForeignKey, Numeric, UUID
from sqlalchemy.orm import relationship
from app.core.database import Base


class SaleReturnItem(Base):
    """Line item for a sale return"""
    __tablename__ = "sale_return_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sale_return_id = Column(UUID(as_uuid=True), ForeignKey("sale_returns.id", ondelete="CASCADE"), nullable=False)
    sale_item_id = Column(UUID(as_uuid=True), ForeignKey("sale_items.id"), nullable=False)
    variant_id = Column(UUID(as_uuid=True), ForeignKey("product_variants.id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    refund_unit_price = Column(Numeric(10, 2), nullable=False)
    total_refund = Column(Numeric(10, 2), nullable=False)

    sale_return = relationship("SaleReturn", back_populates="items")
    sale_item = relationship("SaleItem")
    variant = relationship("ProductVariant")

    def __repr__(self):
        return f"<SaleReturnItem(id={self.id}, return_id={self.sale_return_id}, variant_id={self.variant_id}, qty={self.quantity})>"
