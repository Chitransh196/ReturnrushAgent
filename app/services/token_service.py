import uuid
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from app.models.session_token import SessionToken
from app.config import get_settings

settings = get_settings()


def create_session_token(db: Session, cafe_id: int) -> SessionToken:
    token = str(uuid.uuid4())
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=settings.SESSION_TOKEN_EXPIRE_MINUTES
    )
    session_token = SessionToken(token=token, cafe_id=cafe_id, expires_at=expires_at)
    db.add(session_token)
    db.commit()
    db.refresh(session_token)
    return session_token


def _get_aware_expiry(st: SessionToken) -> datetime:
    if st.expires_at.tzinfo is None:
        return st.expires_at.replace(tzinfo=timezone.utc)
    return st.expires_at


def validate_token_only(db: Session, token: str) -> tuple[bool, str]:
    """
    Check token valid WITHOUT consuming it.
    Used on page load (GET /c/{slug}?t=TOKEN).
    """
    st = db.query(SessionToken).filter(SessionToken.token == token).first()
    if not st:
        return False, "Invalid QR code. Please scan again."
    if datetime.now(timezone.utc) > _get_aware_expiry(st):
        return False, "QR expired. Please scan the screen again for a fresh code."
    if st.used:
        return False, "QR already used. Please scan again for a fresh code."
    return True, ""


def validate_and_consume_token(db: Session, token: str) -> tuple[bool, str, int | None]:
    """
    Validate + mark used. Called on phone submit (POST /capture).
    Returns (is_valid, error_msg, cafe_id).
    """
    st = db.query(SessionToken).filter(SessionToken.token == token).first()
    if not st:
        return False, "Invalid token.", None
    if datetime.now(timezone.utc) > _get_aware_expiry(st):
        return False, "QR expired. Please scan again.", None
    if st.used:
        return False, "QR already used. Please scan again.", None

    st.used = True
    db.commit()
    return True, "", st.cafe_id
