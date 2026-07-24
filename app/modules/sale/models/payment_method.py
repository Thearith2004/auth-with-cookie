"""
PaymentMethod database model
"""
import uuid
from sqlalchemy import Column, String, DateTime, Boolean, UUID
from datetime import datetime
from app.core.database import Base


class PaymentMethod(Base):
    """Payment method model (e.g., Cash, Card, ABA KHQR)"""
    __tablename__ = "payment_methods"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<PaymentMethod(id={self.id}, code={self.code}, name={self.name})>"
