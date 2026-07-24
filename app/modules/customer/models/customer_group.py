"""
CustomerGroup database model
"""
import uuid
from sqlalchemy import Column, String, DateTime, Numeric, Text, UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class CustomerGroup(Base):
    """Customer Group model (e.g. Retail, Wholesale, VIP)"""
    __tablename__ = "customer_groups"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    discount_percentage = Column(Numeric(5, 2), default=0.00, nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    customers = relationship("Customer", back_populates="customer_group")

    def __repr__(self):
        return f"<CustomerGroup(id={self.id}, code={self.code}, name={self.name})>"
