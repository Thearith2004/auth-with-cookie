"""
Auth dependencies — session-based user resolution
"""
from typing import Optional
from fastapi import Depends, HTTPException, status, Cookie
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import session_manager
from app.core.config import settings
from app.modules.auth.models import User
from app.modules.auth.enums import UserRole
from app.modules.auth.service import RolePermissionService


async def get_current_user(
    session_token: Optional[str] = Cookie(
        default=None,
        alias=settings.session_cookie_name
    ),
    db: Session = Depends(get_db)
) -> User:
    """Get authenticated user from session cookie"""
    if not session_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )

    user_id = session_manager.get_user_id_from_token(session_token)

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session"
        )

    user = (
        db.query(User)
        .filter(User.id == user_id, User.is_active.is_(True))
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed"
        )

    return user


async def get_current_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """Ensure authenticated user is admin"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    return current_user


def require_permission(permission_name: str):
    """Dependency factory to require a specific permission for an endpoint"""
    def permission_checker(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
    ) -> User:
        if current_user.role == UserRole.ADMIN:
            return current_user  # Admin has all permissions by default

        if not RolePermissionService.user_has_permission(current_user.role, permission_name, db):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission '{permission_name}' required"
            )
        return current_user

    return permission_checker
