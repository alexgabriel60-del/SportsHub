import hashlib
from datetime import UTC, datetime

from app.extensions import db
from app.models.token import RefreshToken, TokenBlocklist
from app.models.user import User


def get_user_by_email(email: str) -> User | None:
    return (
        db.session.query(User)
        .filter(User.email == email.lower(), User.deleted_at.is_(None))
        .first()
    )


def get_user_by_id(user_id) -> User | None:
    return (
        db.session.query(User)
        .filter(User.id == user_id, User.deleted_at.is_(None))
        .first()
    )


def add_user(user: User):
    db.session.add(user)


def hash_token(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()


def store_refresh_token(*, user_id, raw_token: str, expires_at, device_info: str | None):
    rt = RefreshToken(
        user_id=user_id,
        token_hash=hash_token(raw_token),
        expires_at=expires_at,
        device_info=device_info,
    )
    db.session.add(rt)
    return rt


def get_active_refresh_token(raw_token: str) -> RefreshToken | None:
    h = hash_token(raw_token)
    return (
        db.session.query(RefreshToken)
        .filter(
            RefreshToken.token_hash == h,
            RefreshToken.revoked_at.is_(None),
            RefreshToken.expires_at > datetime.now(UTC),
        )
        .first()
    )


def revoke_refresh_token(rt: RefreshToken):
    rt.revoked_at = datetime.now(UTC)


def revoke_all_user_refresh_tokens(user_id):
    now = datetime.now(UTC)
    db.session.query(RefreshToken).filter(
        RefreshToken.user_id == user_id, RefreshToken.revoked_at.is_(None)
    ).update({"revoked_at": now})


def blocklist_jti(jti: str, expires_at):
    db.session.add(TokenBlocklist(jti=jti, expires_at=expires_at))


def is_jti_blocklisted(jti: str) -> bool:
    return db.session.query(TokenBlocklist).filter_by(jti=jti).first() is not None
