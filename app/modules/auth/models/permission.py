"""
Permission database model
"""
import uuid
from sqlalchemy import Column, String, DateTime, UUID
from datetime import datetime
from app.core.database import Base


class Permission(Base):
    """Permission model"""
    __tablename__ = "permissions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), unique=True, index=True, nullable=False)
    description = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<Permission(id={self.id}, name={self.name})>"
