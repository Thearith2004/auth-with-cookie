"""
Payment database model
"""
import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Numeric, UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class Payment(Base):
    """Payment transaction model"""
    __tablename__ = "payments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sale_id = Column(UUID(as_uuid=True), ForeignKey("sales.id", ondelete="CASCADE"), nullable=False)
    payment_method_id = Column(UUID(as_uuid=True), ForeignKey("payment_methods.id"), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    transaction_reference = Column(String(100), nullable=True)
    status = Column(String(50), default="SUCCESS", nullable=False)
    paid_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    sale = relationship("Sale", back_populates="payments")
    payment_method = relationship("PaymentMethod")

    def __repr__(self):
        return f"<Payment(id={self.id}, sale_id={self.sale_id}, amount={self.amount})>"
