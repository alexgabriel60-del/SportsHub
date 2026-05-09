from sqlalchemy import func, or_

from app.extensions import db
from app.models.user import User


def list_users(*, page: int, per_page: int, search: str | None):
    q = db.session.query(User).filter(User.deleted_at.is_(None))
    if search:
        like = f"%{search.lower()}%"
        q = q.filter(
            or_(
                func.lower(User.email).like(like),
                func.lower(User.full_name).like(like),
            )
        )
    total = q.count()
    items = (
        q.order_by(User.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )
    return items, total


def get_user(user_id) -> User | None:
    return (
        db.session.query(User)
        .filter(User.id == user_id, User.deleted_at.is_(None))
        .first()
    )
