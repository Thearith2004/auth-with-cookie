"""
Receipt database model
"""
import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class Receipt(Base):
    """Receipt model issued for a sale"""
    __tablename__ = "receipts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    receipt_number = Column(String(50), unique=True, index=True, nullable=False)
    sale_id = Column(UUID(as_uuid=True), ForeignKey("sales.id", ondelete="CASCADE"), unique=True, nullable=False)
    issued_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    receipt_data = Column(Text, nullable=True)  # Snapshot format
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    sale = relationship("Sale", back_populates="receipt")

    def __repr__(self):
        return f"<Receipt(id={self.id}, receipt_number={self.receipt_number})>"
