"""
RolePermission database model
"""
import uuid
from sqlalchemy import Column, DateTime, ForeignKey, UniqueConstraint, Enum as SQLEnum, UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base
from app.modules.auth.enums import UserRole


class RolePermission(Base):
    """Mapping between roles and permissions"""
    __tablename__ = "role_permissions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    role = Column(
        SQLEnum(UserRole, values_callable=lambda x: [e.value for e in x], native_enum=False, length=50),
        nullable=False
    )
    permission_id = Column(UUID(as_uuid=True), ForeignKey("permissions.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    permission = relationship("Permission")

    __table_args__ = (
        UniqueConstraint("role", "permission_id", name="uq_role_permission"),
    )

    def __repr__(self):
        return f"<RolePermission(id={self.id}, role={self.role}, permission_id={self.permission_id})>"
