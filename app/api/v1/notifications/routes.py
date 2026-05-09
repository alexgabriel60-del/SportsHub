from datetime import UTC, datetime

from apiflask import APIBlueprint, Schema
from apiflask.fields import Boolean, Integer
from apiflask.validators import Range
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.core.errors import NotFoundError
from app.extensions import db
from app.models.notification import Notification

bp = APIBlueprint("notifications", __name__, tag="Notifications")


class NotifQuerySchema(Schema):
    unread = Boolean(load_default=False)
    page = Integer(load_default=1)
    per_page = Integer(load_default=20, validate=Range(min=1, max=100))


def _pub(n):
    return {
        "id": n.id, "type": n.type, "payload": n.payload,
        "read_at": n.read_at.isoformat() if n.read_at else None,
        "created_at": n.created_at.isoformat(),
    }


def notify(user_id, type_: str, payload: dict):
    n = Notification(user_id=user_id, type=type_, payload=payload)
    db.session.add(n)


@bp.get("/me")
@bp.input(NotifQuerySchema, location="query")
@jwt_required()
@bp.doc(summary="List my notifications")
def list_my(query_data):
    user_id = get_jwt_identity()
    q = db.session.query(Notification).filter_by(user_id=user_id)
    if query_data.get("unread"):
        q = q.filter(Notification.read_at.is_(None))
    total = q.count()
    page = query_data["page"]
    per_page = query_data["per_page"]
    items = q.order_by(Notification.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return {"items": [_pub(n) for n in items], "total": total, "page": page, "per_page": per_page}


@bp.post("/<int:notif_id>/read")
@jwt_required()
@bp.doc(summary="Mark a notification as read")
def mark_read(notif_id):
    n = db.session.get(Notification, notif_id)
    if not n or str(n.user_id) != str(get_jwt_identity()):
        raise NotFoundError("Notification not found")
    n.read_at = datetime.now(UTC)
    db.session.commit()
    return _pub(n)


@bp.post("/read-all")
@jwt_required()
@bp.doc(summary="Mark all notifications as read")
def mark_all_read():
    now = datetime.now(UTC)
    db.session.query(Notification).filter_by(
        user_id=get_jwt_identity()
    ).filter(Notification.read_at.is_(None)).update({"read_at": now})
    db.session.commit()
    return {"ok": True}
