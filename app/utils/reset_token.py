import secrets
import hashlib
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.reset_token import ResetToken
from app.models.user import User


def generate_reset_token() -> str:
    return secrets.token_hex(32)


def create_reset_token(db: Session, user_id: int, expires_hours: int = 1) -> str:
    raw_token = generate_reset_token()

    hashed_token = hashlib.sha256(raw_token.encode()).hexdigest()

    reset_token = ResetToken(
        token=hashed_token,
        user_id=user_id,
        expires_at=datetime.utcnow() + timedelta(hours=expires_hours),
        used=0
    )

    db.add(reset_token)
    db.commit()

    return raw_token


def verify_reset_token(db: Session, raw_token: str) -> User | None:

    hashed_token = hashlib.sha256(raw_token.encode()).hexdigest()

    reset_token = db.query(ResetToken).filter(
        ResetToken.token == hashed_token,
        ResetToken.used == 0,
        ResetToken.expires_at > datetime.utcnow()
    ).first()

    if not reset_token:
        return None

    user = db.query(User).filter(User.id == reset_token.user_id).first()

    return user


def mark_token_as_used(db: Session, raw_token: str) -> bool:

    hashed_token = hashlib.sha256(raw_token.encode()).hexdigest()

    reset_token = db.query(ResetToken).filter(
        ResetToken.token == hashed_token,
        ResetToken.used == 0
    ).first()

    if reset_token:
        reset_token.used = 1
        db.commit()
        return True

    return False


def cleanup_expired_tokens(db: Session):

    db.query(ResetToken).filter(
        ResetToken.expires_at < datetime.utcnow()
    ).delete()
    db.commit()