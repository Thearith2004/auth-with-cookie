import random
import time
from typing import Optional, Dict, Tuple, Any
from passlib.context import CryptContext
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from app.core.config import settings

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    return pwd_context.verify(
        plain_password,
        hashed_password
    )


class SessionManager:

    def __init__(
        self,
        secret_key: str = settings.session_secret_key
    ):
        self.serializer = URLSafeTimedSerializer(secret_key)

    def create_session_token(self, user_id: Any) -> str:
        return self.serializer.dumps(
            {"user_id": str(user_id)},
            salt="session"
        )

    def get_user_id_from_token(
        self,
        token: str,
        max_age: int = settings.session_cookie_max_age
    ) -> Optional[str]:

        try:
            data = self.serializer.loads(
                token,
                salt="session",
                max_age=max_age
            )

            return data.get("user_id")

        except (BadSignature, SignatureExpired):
            return None


session_manager = SessionManager()


# ── OTP store ──────────────────────────────────────────────────────────────
# Maps email -> (otp_code, expiry_timestamp, verified)
_otp_store: Dict[str, Tuple[str, float, bool]] = {}

OTP_TTL_SECONDS = 600  # 10 minutes


class OTPManager:
    """Simple in-memory OTP manager for forgot-password flow."""

    @staticmethod
    def generate_otp(email: str) -> str:
        """Generate a 6-digit OTP, store it, and return it."""
        otp = str(random.randint(100_000, 999_999))
        expiry = time.time() + OTP_TTL_SECONDS
        _otp_store[email] = (otp, expiry, False)
        # In production replace the line below with a real email send.
        print(f"[OTP] {email} -> {otp}  (expires in {OTP_TTL_SECONDS}s)")
        return otp

    @staticmethod
    def verify_otp(email: str, otp: str) -> bool:
        """Verify OTP for an email. Marks it as verified on success."""
        entry = _otp_store.get(email)
        if not entry:
            return False
        stored_otp, expiry, _ = entry
        if time.time() > expiry:
            _otp_store.pop(email, None)
            return False
        if stored_otp != otp:
            return False
        # Mark as verified so reset-password can use it
        _otp_store[email] = (stored_otp, expiry, True)
        return True

    @staticmethod
    def is_verified(email: str) -> bool:
        """Return True if the OTP for this email was already verified."""
        entry = _otp_store.get(email)
        if not entry:
            return False
        stored_otp, expiry, verified = entry
        if time.time() > expiry:
            _otp_store.pop(email, None)
            return False
        return verified

    @staticmethod
    def clear(email: str) -> None:
        """Remove the OTP entry after a successful password reset."""
        _otp_store.pop(email, None)


otp_manager = OTPManager()