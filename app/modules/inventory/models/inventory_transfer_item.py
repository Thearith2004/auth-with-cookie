"""
InventoryTransferItem database model
"""
import uuid
from sqlalchemy import Column, Integer, ForeignKey, UUID
from sqlalchemy.orm import relationship
from app.core.database import Base


class InventoryTransferItem(Base):
    """Line item for an inventory transfer"""
    __tablename__ = "inventory_transfer_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    transfer_id = Column(UUID(as_uuid=True), ForeignKey("inventory_transfers.id", ondelete="CASCADE"), nullable=False)
    variant_id = Column(UUID(as_uuid=True), ForeignKey("product_variants.id"), nullable=False)
    quantity = Column(Integer, nullable=False)

    transfer = relationship("InventoryTransfer", back_populates="items")
    variant = relationship("ProductVariant")

    def __repr__(self):
        return f"<InventoryTransferItem(id={self.id}, variant_id={self.variant_id}, qty={self.quantity})>"
