"""
Security utilities for password hashing and JWT tokens
"""
from typing import Optional
from passlib.context import CryptContext
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password: str) -> str:
    """Hash a password using bcrypt"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against a hashed password"""
    return pwd_context.verify(plain_password, hashed_password)


class SessionManager:
    """Manage session tokens using itsdangerous serialization"""
    
    def __init__(self, secret_key: str = settings.session_secret_key):
        self.serializer = URLSafeTimedSerializer(secret_key)
    
    def create_session_token(self, user_id: int) -> str:
        """Create a signed session token for a user"""
        return self.serializer.dumps({"user_id": user_id})
    
    def get_user_id_from_token(self, token: str, max_age: int = settings.session_cookie_max_age) -> Optional[int]:
        """Extract user_id from a session token"""
        try:
            data = self.serializer.loads(token, max_age=max_age)
            return data.get("user_id")
        except (BadSignature, SignatureExpired):
            return None


session_manager = SessionManager()

