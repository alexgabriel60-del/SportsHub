from functools import wraps

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from flask_jwt_extended import get_jwt

from app.core.errors import ForbiddenError, NotFoundError

_ph = PasswordHasher()


def hash_password(plain: str) -> str:
    return _ph.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return _ph.verify(hashed, plain)
    except VerifyMismatchError:
        return False


def require_roles(*roles: str):
    def deco(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            claims = get_jwt()
            user_roles = set(claims.get("roles", []))
            if not user_roles.intersection(roles):
                raise ForbiddenError("Insufficient role")
            return fn(*args, **kwargs)
        return wrapper
    return deco


def require_owner(loader, *, owner_field: str = "user_id"):
    def deco(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            from flask_jwt_extended import get_jwt_identity
            obj = loader(**kwargs)
            if obj is None:
                raise NotFoundError("Resource not found")
            user_id = get_jwt_identity()
            if str(getattr(obj, owner_field)) != str(user_id):
                raise ForbiddenError("Not the owner")
            return fn(*args, **kwargs)
        return wrapper
    return deco
