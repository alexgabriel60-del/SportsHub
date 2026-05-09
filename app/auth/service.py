import secrets
from datetime import UTC, datetime

from flask import current_app
from flask_jwt_extended import create_access_token, create_refresh_token, decode_token

from app.auth import repository as repo
from app.core.errors import ConflictError, UnauthorizedError
from app.core.security import hash_password, verify_password
from app.extensions import db
from app.models.role import Role
from app.models.user import User


def register(*, email: str, password: str, full_name: str, phone: str | None) -> User:
    email = email.lower().strip()
    if repo.get_user_by_email(email):
        raise ConflictError("Email already registered", details={"email": "taken"})
    user = User(
        email=email,
        password_hash=hash_password(password),
        full_name=full_name,
        phone=phone,
        is_active=True,
    )
    default_role = db.session.query(Role).filter_by(name="user").first()
    if default_role:
        user.roles.append(default_role)
    repo.add_user(user)
    db.session.commit()
    return user


def authenticate(*, email: str, password: str) -> User:
    user = repo.get_user_by_email(email.lower().strip())
    if not user or not user.is_active:
        raise UnauthorizedError("Invalid credentials")
    if not verify_password(password, user.password_hash):
        raise UnauthorizedError("Invalid credentials")
    return user


def issue_token_pair(user: User, *, device_info: str | None = None) -> dict:
    additional_claims = {"roles": [r.name for r in user.roles]}
    access = create_access_token(identity=str(user.id), additional_claims=additional_claims)
    raw_refresh = secrets.token_urlsafe(64)
    refresh = create_refresh_token(
        identity=str(user.id), additional_claims={"rt": raw_refresh}
    )
    expires = datetime.now(UTC) + current_app.config["JWT_REFRESH_TOKEN_EXPIRES"]
    repo.store_refresh_token(
        user_id=user.id,
        raw_token=raw_refresh,
        expires_at=expires,
        device_info=device_info,
    )
    db.session.commit()
    return {"access_token": access, "refresh_token": refresh}


def rotate_refresh(*, refresh_jwt: str) -> dict:
    try:
        decoded = decode_token(refresh_jwt)
    except Exception as e:
        raise UnauthorizedError("Invalid refresh token") from e
    raw = decoded.get("rt")
    if not raw:
        raise UnauthorizedError("Invalid refresh token")
    rt = repo.get_active_refresh_token(raw)
    if not rt:
        raise UnauthorizedError("Refresh token revoked or expired")
    repo.revoke_refresh_token(rt)
    user = repo.get_user_by_id(rt.user_id)
    if not user:
        raise UnauthorizedError("User not found")
    return issue_token_pair(user)


def logout(*, refresh_jwt: str | None, access_jti: str | None, access_exp):
    if refresh_jwt:
        try:
            raw = decode_token(refresh_jwt).get("rt")
            rt = repo.get_active_refresh_token(raw) if raw else None
            if rt:
                repo.revoke_refresh_token(rt)
        except Exception:  # noqa: S110 — best-effort revocation; invalid tokens are not an error
            pass
    if access_jti and access_exp:
        repo.blocklist_jti(access_jti, datetime.fromtimestamp(access_exp, tz=UTC))
    db.session.commit()
