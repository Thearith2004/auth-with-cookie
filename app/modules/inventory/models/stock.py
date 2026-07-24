"""
Stock database model
"""
import uuid
from sqlalchemy import Column, Integer, DateTime, ForeignKey, UniqueConstraint, UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class Stock(Base):
    """Stock quantity per product variant per warehouse"""
    __tablename__ = "stocks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    variant_id = Column(UUID(as_uuid=True), ForeignKey("product_variants.id", ondelete="CASCADE"), nullable=False)
    warehouse_id = Column(UUID(as_uuid=True), ForeignKey("warehouses.id", ondelete="CASCADE"), nullable=False)
    quantity = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    variant = relationship("ProductVariant")
    warehouse = relationship("Warehouse")

    __table_args__ = (
        UniqueConstraint("variant_id", "warehouse_id", name="uq_stock_variant_warehouse"),
    )

    def __repr__(self):
        return f"<Stock(id={self.id}, variant_id={self.variant_id}, warehouse_id={self.warehouse_id}, qty={self.quantity})>"
