from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta, timezone
from typing import Optional
from app.config import get_settings

settings = get_settings()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        return None


import hmac
import hashlib
import time


def sign_gate_cookie(cafe_id: int, secret_key: str) -> str:
    """Sign a short-lived gate cookie. Format: timestamp.hmac"""
    ts = str(int(time.time()))
    payload = f"{cafe_id}:{ts}"
    sig = hmac.new(secret_key.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return f"{payload}.{sig}"


def verify_gate_cookie(value: str, cafe_id: int, secret_key: str, max_age: int = 30) -> bool:
    """Verify gate cookie. Returns False if tampered, wrong cafe, or expired."""
    try:
        payload, sig = value.rsplit(".", 1)
        cid_str, ts_str = payload.split(":")
        if int(cid_str) != cafe_id:
            return False
        expected_sig = hmac.new(secret_key.encode(), payload.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected_sig):
            return False
        if time.time() - int(ts_str) > max_age:
            return False
        return True
    except Exception:
        return False
