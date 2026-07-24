"""
SaleReturn database model
"""
import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Numeric, Enum as SQLEnum, Text, UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base
from app.modules.returns.enums import ReturnStatus


class SaleReturn(Base):
    """SaleReturn header model"""
    __tablename__ = "sale_returns"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    return_number = Column(String(50), unique=True, index=True, nullable=False)
    sale_id = Column(UUID(as_uuid=True), ForeignKey("sales.id"), nullable=False)
    warehouse_id = Column(UUID(as_uuid=True), ForeignKey("warehouses.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    status = Column(
        SQLEnum(ReturnStatus, values_callable=lambda x: [e.value for e in x], native_enum=False, length=50),
        default=ReturnStatus.COMPLETED,
        nullable=False
    )
    total_refund_amount = Column(Numeric(10, 2), nullable=False)
    reason = Column(String(255), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    sale = relationship("Sale")
    warehouse = relationship("Warehouse")
    user = relationship("User")
    items = relationship("SaleReturnItem", back_populates="sale_return", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<SaleReturn(id={self.id}, number={self.return_number}, total={self.total_refund_amount})>"
