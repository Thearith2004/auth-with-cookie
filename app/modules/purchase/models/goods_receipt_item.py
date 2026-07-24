"""
GoodsReceiptItem database model
"""
import uuid
from sqlalchemy import Column, Integer, ForeignKey, UUID
from sqlalchemy.orm import relationship
from app.core.database import Base


class GoodsReceiptItem(Base):
    """Line item for a goods receipt"""
    __tablename__ = "goods_receipt_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    goods_receipt_id = Column(UUID(as_uuid=True), ForeignKey("goods_receipts.id", ondelete="CASCADE"), nullable=False)
    po_item_id = Column(UUID(as_uuid=True), ForeignKey("purchase_order_items.id"), nullable=False)
    variant_id = Column(UUID(as_uuid=True), ForeignKey("product_variants.id"), nullable=False)
    quantity_received = Column(Integer, nullable=False)

    goods_receipt = relationship("GoodsReceipt", back_populates="items")
    po_item = relationship("PurchaseOrderItem")
    variant = relationship("ProductVariant")

    def __repr__(self):
        return f"<GoodsReceiptItem(id={self.id}, gr_id={self.goods_receipt_id}, variant_id={self.variant_id}, qty={self.quantity_received})>"
