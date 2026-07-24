"""
Warehouse database model
"""
import uuid
from sqlalchemy import Column, String, DateTime, Boolean, Text, UUID
from datetime import datetime
from app.core.database import Base


class Warehouse(Base):
    """Warehouse model"""
    __tablename__ = "warehouses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    address = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Warehouse(id={self.id}, code={self.code}, name={self.name})>"
