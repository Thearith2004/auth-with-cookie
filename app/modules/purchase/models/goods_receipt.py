"""
GoodsReceipt database model
"""
import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class GoodsReceipt(Base):
    """Goods Receipt header model for received shipments against a Purchase Order"""
    __tablename__ = "goods_receipts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    gr_number = Column(String(50), unique=True, index=True, nullable=False)
    purchase_order_id = Column(UUID(as_uuid=True), ForeignKey("purchase_orders.id"), nullable=False)
    warehouse_id = Column(UUID(as_uuid=True), ForeignKey("warehouses.id"), nullable=False)
    received_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    received_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    purchase_order = relationship("PurchaseOrder", back_populates="goods_receipts")
    warehouse = relationship("Warehouse")
    received_by_user = relationship("User")
    items = relationship("GoodsReceiptItem", back_populates="goods_receipt", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<GoodsReceipt(id={self.id}, gr_number={self.gr_number}, po_id={self.purchase_order_id})>"
