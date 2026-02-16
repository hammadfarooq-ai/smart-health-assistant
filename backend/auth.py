"""JWT auth and password hashing."""
from datetime import datetime, timedelta
from typing import Optional
import hashlib
import uuid
import jwt
from passlib.context import CryptContext
from backend.config import get_settings
from backend.models.user import UserRole

settings = get_settings()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_user_id(identifier: str) -> str:
    """Hash user ID for storage (privacy)."""
    return hashlib.sha256(f"{identifier}{settings.secret_key}".encode()).hexdigest()[:64]


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=settings.access_token_expire_minutes))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def decode_token(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except Exception:
        return None


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def generate_guest_id() -> str:
    return hash_user_id(str(uuid.uuid4()))
