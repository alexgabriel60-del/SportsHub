from app.api.v1.users import repository as repo
from app.core.errors import NotFoundError, UnauthorizedError
from app.core.security import hash_password, verify_password
from app.extensions import db


def update_profile(user_id, data: dict):
    user = repo.get_user(user_id)
    if not user:
        raise NotFoundError("User not found")
    for k, v in data.items():
        if v is not None:
            setattr(user, k, v)
    db.session.commit()
    return user


def change_password(user_id, current_password: str, new_password: str):
    user = repo.get_user(user_id)
    if not user:
        raise NotFoundError("User not found")
    if not verify_password(current_password, user.password_hash):
        raise UnauthorizedError("Current password is incorrect")
    user.password_hash = hash_password(new_password)
    db.session.commit()


def soft_delete(user_id):
    user = repo.get_user(user_id)
    if not user:
        raise NotFoundError("User not found")
    user.soft_delete()
    user.is_active = False
    db.session.commit()
