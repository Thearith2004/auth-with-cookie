"""
Authentication controller with business logic
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.user import User
from app.schemas.user import UserLogin, UserResponse, UserUpdate, ChangePassword
from app.core.security import get_password_hash, verify_password


class AuthController:
    """Handle authentication operations"""
    
    @staticmethod
    def authenticate_user(login_data: UserLogin, db: Session) -> User:
        """Authenticate user by email and password"""
        # Find user by email
        user = db.query(User).filter(User.email == login_data.email).first()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Verify password
        if not verify_password(login_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Check if user is active
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )
        
        return user

    @staticmethod
    def update_user(user: User, update_data: UserUpdate, db: Session) -> User:
        """Update user details"""
        if update_data.email is not None:
            # Check if email is already taken by another user
            existing = db.query(User).filter(User.email == update_data.email, User.id != user.id).first()
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already in use"
                )
            user.email = update_data.email

        if update_data.full_name is not None:
            user.full_name = update_data.full_name

        if update_data.password is not None:
            user.hashed_password = get_password_hash(update_data.password)

        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def change_password(user: User, data: ChangePassword, db: Session):
        """Change user password after verifying current password"""
        # Verify current password
        if not verify_password(data.current_password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Incorrect current password"
            )
        
        # Verify new password is not the same as current
        if verify_password(data.new_password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="New password cannot be the same as current password"
            )

        # Update password
        user.hashed_password = get_password_hash(data.new_password)
        db.commit()
