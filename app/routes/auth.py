"""
Authentication routes
"""
from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.user import UserLogin, UserResponse, LoginResponse, UserUpdate, ChangePassword
from app.controllers.auth_controller import AuthController
from app.core.security import session_manager
from app.dependencies.auth import get_current_user, get_current_admin
from app.config import settings

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
def login(login_data: UserLogin, response: Response, db: Session = Depends(get_db)):
    """
    Login endpoint - authenticates user and sets session cookie
    """
    # Authenticate user
    user = AuthController.authenticate_user(login_data, db)
    
    # Create session token
    session_token = session_manager.create_session_token(user.id)
    
    # Set session cookie
    response.set_cookie(
        key=settings.session_cookie_name,
        value=session_token,
        max_age=settings.session_cookie_max_age,
        secure=settings.session_cookie_secure,
        httponly=settings.session_cookie_httponly,
        samesite=settings.session_cookie_samesite
    )
    
    return {
        "message": "Login successful",
        "user": UserResponse.from_orm(user)
    }


@router.post("/logout")
def logout(response: Response):
    """Logout endpoint - clear session cookie"""
    response.delete_cookie(settings.session_cookie_name)
    return {"message": "Logout successful"}


@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user = Depends(get_current_user)):
    """Get current authenticated user info"""
    return UserResponse.from_orm(current_user)


@router.put("/me", response_model=UserResponse)
def update_profile(
    update_data: UserUpdate,
    current_user = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update profile endpoint for admin users"""
    updated_user = AuthController.update_user(current_user, update_data, db)
    return UserResponse.from_orm(updated_user)


@router.post("/change-password")
def change_password(
    data: ChangePassword,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Change password endpoint for authenticated users"""
    AuthController.change_password(current_user, data, db)
    return {"message": "Password changed successfully"}

