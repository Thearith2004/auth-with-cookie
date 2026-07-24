"""
PurchaseReturnItem database model
"""
import uuid
from sqlalchemy import Column, Integer, ForeignKey, Numeric, UUID
from sqlalchemy.orm import relationship
from app.core.database import Base


class PurchaseReturnItem(Base):
    """Line item for a purchase return"""
    __tablename__ = "purchase_return_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    purchase_return_id = Column(UUID(as_uuid=True), ForeignKey("purchase_returns.id", ondelete="CASCADE"), nullable=False)
    po_item_id = Column(UUID(as_uuid=True), ForeignKey("purchase_order_items.id"), nullable=False)
    variant_id = Column(UUID(as_uuid=True), ForeignKey("product_variants.id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_cost = Column(Numeric(10, 2), nullable=False)
    total_refund = Column(Numeric(10, 2), nullable=False)

    purchase_return = relationship("PurchaseReturn", back_populates="items")
    po_item = relationship("PurchaseOrderItem")
    variant = relationship("ProductVariant")

    def __repr__(self):
        return f"<PurchaseReturnItem(id={self.id}, return_id={self.purchase_return_id}, variant_id={self.variant_id}, qty={self.quantity})>"
