from datetime import UTC, datetime

from apiflask import APIBlueprint, Schema
from apiflask.fields import String
from apiflask.validators import Length
from flask_jwt_extended import jwt_required
from sqlalchemy.exc import IntegrityError

from app.core.errors import ConflictError, NotFoundError
from app.core.security import require_roles
from app.extensions import db
from app.models.achievement import Achievement, UserAchievement
from app.models.user import User

bp = APIBlueprint("achievements", __name__, tag="Achievements")


class AchievementCreateSchema(Schema):
    code = String(required=True, validate=Length(min=2, max=64))
    name = String(required=True, validate=Length(min=2, max=255))
    description = String(validate=Length(max=512))
    icon_url = String(validate=Length(max=512))


def _pub(a):
    return {"id": a.id, "code": a.code, "name": a.name,
            "description": a.description, "icon_url": a.icon_url}


@bp.get("")
@bp.doc(summary="List all achievements")
def list_achievements():
    items = db.session.query(Achievement).order_by(Achievement.name).all()
    return {"items": [_pub(a) for a in items]}


@bp.get("/users/<uuid:user_id>")
@bp.doc(summary="List achievements earned by a user")
def user_achievements(user_id):
    rows = db.session.query(UserAchievement).filter_by(user_id=user_id).all()
    result = []
    for ua in rows:
        a = db.session.get(Achievement, ua.achievement_id)
        if a:
            entry = _pub(a)
            entry["earned_at"] = ua.earned_at.isoformat()
            result.append(entry)
    return {"items": result}


@bp.post("")
@bp.input(AchievementCreateSchema)
@jwt_required()
@require_roles("admin")
@bp.doc(summary="Create an achievement (admin only)")
def create_achievement(json_data):
    a = Achievement(**json_data)
    db.session.add(a)
    db.session.commit()
    return _pub(a), 201


@bp.post("/grant/<uuid:user_id>/<string:code>")
@jwt_required()
@require_roles("admin")
@bp.doc(summary="Grant an achievement to a user (admin only)")
def grant(user_id, code):
    user = db.session.query(User).filter_by(id=user_id).first()
    if not user:
        raise NotFoundError("User not found")
    ach = db.session.query(Achievement).filter_by(code=code).first()
    if not ach:
        raise NotFoundError(f"Achievement '{code}' not found")
    ua = UserAchievement(user_id=user_id, achievement_id=ach.id, earned_at=datetime.now(UTC))
    db.session.add(ua)
    try:
        db.session.commit()
    except IntegrityError as e:
        db.session.rollback()
        raise ConflictError("User already has this achievement") from e
    return {"ok": True, "earned_at": ua.earned_at.isoformat()}
