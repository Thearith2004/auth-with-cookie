"""
InventoryTransfer database model
"""
import uuid
from sqlalchemy import Column, DateTime, ForeignKey, Enum as SQLEnum, Text, UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base
from app.modules.inventory.enums import TransferStatus


class InventoryTransfer(Base):
    """Stock transfer between two warehouses"""
    __tablename__ = "inventory_transfers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    from_warehouse_id = Column(UUID(as_uuid=True), ForeignKey("warehouses.id"), nullable=False)
    to_warehouse_id = Column(UUID(as_uuid=True), ForeignKey("warehouses.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    status = Column(
        SQLEnum(TransferStatus, values_callable=lambda x: [e.value for e in x], native_enum=False, length=50),
        default=TransferStatus.PENDING,
        nullable=False
    )
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    from_warehouse = relationship("Warehouse", foreign_keys=[from_warehouse_id])
    to_warehouse = relationship("Warehouse", foreign_keys=[to_warehouse_id])
    user = relationship("User")
    items = relationship("InventoryTransferItem", back_populates="transfer", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<InventoryTransfer(id={self.id}, from={self.from_warehouse_id}, to={self.to_warehouse_id}, status={self.status})>"
