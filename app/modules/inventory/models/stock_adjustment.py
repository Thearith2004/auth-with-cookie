"""
StockAdjustment database model
"""
import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class StockAdjustment(Base):
    """Stock adjustment header"""
    __tablename__ = "stock_adjustments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    warehouse_id = Column(UUID(as_uuid=True), ForeignKey("warehouses.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    reason = Column(String(255), nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    warehouse = relationship("Warehouse")
    user = relationship("User")
    items = relationship("StockAdjustmentItem", back_populates="adjustment", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<StockAdjustment(id={self.id}, warehouse_id={self.warehouse_id}, reason={self.reason})>"
