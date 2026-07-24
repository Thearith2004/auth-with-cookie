"""
StockMovement database model
"""
import uuid
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum, Text, UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base
from app.modules.inventory.enums import MovementType


class StockMovement(Base):
    """Audit log of stock movements"""
    __tablename__ = "stock_movements"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    variant_id = Column(UUID(as_uuid=True), ForeignKey("product_variants.id", ondelete="CASCADE"), nullable=False)
    warehouse_id = Column(UUID(as_uuid=True), ForeignKey("warehouses.id", ondelete="CASCADE"), nullable=False)
    movement_type = Column(
        SQLEnum(MovementType, values_callable=lambda x: [e.value for e in x], native_enum=False, length=50),
        nullable=False
    )
    quantity = Column(Integer, nullable=False)
    reference_type = Column(String(50), nullable=True)  # e.g. "ADJUSTMENT", "TRANSFER"
    reference_id = Column(UUID(as_uuid=True), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    variant = relationship("ProductVariant")
    warehouse = relationship("Warehouse")

    def __repr__(self):
        return f"<StockMovement(id={self.id}, type={self.movement_type}, qty={self.quantity})>"
