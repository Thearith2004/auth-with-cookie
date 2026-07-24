"""
PurchaseOrderItem database model
"""
import uuid
from sqlalchemy import Column, Integer, ForeignKey, Numeric, UUID
from sqlalchemy.orm import relationship
from app.core.database import Base


class PurchaseOrderItem(Base):
    """Line item for a purchase order"""
    __tablename__ = "purchase_order_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    purchase_order_id = Column(UUID(as_uuid=True), ForeignKey("purchase_orders.id", ondelete="CASCADE"), nullable=False)
    variant_id = Column(UUID(as_uuid=True), ForeignKey("product_variants.id"), nullable=False)
    quantity_ordered = Column(Integer, nullable=False)
    quantity_received = Column(Integer, default=0, nullable=False)
    unit_cost = Column(Numeric(10, 2), nullable=False)
    total_cost = Column(Numeric(10, 2), nullable=False)

    purchase_order = relationship("PurchaseOrder", back_populates="items")
    variant = relationship("ProductVariant")

    def __repr__(self):
        return f"<PurchaseOrderItem(id={self.id}, po_id={self.purchase_order_id}, variant_id={self.variant_id}, ordered={self.quantity_ordered})>"
