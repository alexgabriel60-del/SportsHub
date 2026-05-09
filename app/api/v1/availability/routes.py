from datetime import time

from apiflask import APIBlueprint, Schema
from apiflask.fields import Integer, List, Nested, String
from apiflask.validators import Range
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.extensions import db
from app.models.user_availability import UserAvailability

bp = APIBlueprint("availability", __name__, tag="Availability")


class SlotSchema(Schema):
    day_of_week = Integer(required=True, validate=Range(min=0, max=6))
    start_time = String(required=True)
    end_time = String(required=True)


class AvailabilitySchema(Schema):
    slots = List(Nested(SlotSchema), required=True)


def _pub(a):
    return {
        "id": a.id, "user_id": str(a.user_id),
        "day_of_week": a.day_of_week,
        "start_time": str(a.start_time), "end_time": str(a.end_time),
    }


@bp.get("/users/<uuid:user_id>/availability")
@bp.doc(summary="Get user's weekly availability")
def get_availability(user_id):
    items = db.session.query(UserAvailability).filter_by(user_id=user_id).order_by(
        UserAvailability.day_of_week, UserAvailability.start_time
    ).all()
    return {"items": [_pub(a) for a in items]}


@bp.put("/users/me/availability")
@bp.input(AvailabilitySchema)
@jwt_required()
@bp.doc(summary="Replace own weekly availability")
def set_availability(json_data):
    user_id = get_jwt_identity()
    db.session.query(UserAvailability).filter_by(user_id=user_id).delete()
    for slot in json_data["slots"]:
        start = time.fromisoformat(slot["start_time"])
        end = time.fromisoformat(slot["end_time"])
        db.session.add(UserAvailability(
            user_id=user_id,
            day_of_week=slot["day_of_week"],
            start_time=start, end_time=end,
        ))
    db.session.commit()
    items = db.session.query(UserAvailability).filter_by(user_id=user_id).all()
    return {"items": [_pub(a) for a in items]}
