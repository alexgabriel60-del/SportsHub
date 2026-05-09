from datetime import time as dtime

from apiflask import APIBlueprint
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.api.v1.venues_fields import repository as repo
from app.api.v1.venues_fields.schemas import (
    FieldCreateSchema,
    FieldUpdateSchema,
    SlotCreateSchema,
    VenueCreateSchema,
    VenueQuerySchema,
    VenueUpdateSchema,
)
from app.core.errors import ForbiddenError, NotFoundError, ValidationError
from app.core.pagination import paginate_response
from app.extensions import db
from app.models.role import Role
from app.models.user import User

bp = APIBlueprint("venues_fields", __name__, tag="Venues & Fields")


def _venue_pub(v):
    return {
        "id": str(v.id), "name": v.name, "address": v.address,
        "lat": v.lat, "lng": v.lng, "description": v.description,
        "owner_id": str(v.owner_id),
    }


def _field_pub(f):
    return {
        "id": str(f.id), "venue_id": str(f.venue_id), "sport_id": f.sport_id,
        "name": f.name, "capacity": f.capacity,
        "price_per_hour": float(f.price_per_hour or 0),
        "surface_type": f.surface_type,
    }


def _slot_pub(s):
    return {
        "id": str(s.id), "field_id": str(s.field_id),
        "day_of_week": s.day_of_week,
        "start_time": str(s.start_time), "end_time": str(s.end_time),
        "is_active": s.is_active,
    }


# ── Venues ────────────────────────────────────────────────────────
@bp.get("/venues")
@bp.input(VenueQuerySchema, location="query")
@bp.doc(summary="List venues with optional geo/sport/search filter")
def list_venues(query_data):
    items, total = repo.list_venues(**query_data)
    return paginate_response(
        items=[_venue_pub(v) for v in items],
        page=query_data["page"], per_page=query_data["per_page"], total=total,
    )


@bp.get("/venues/<uuid:venue_id>")
@bp.doc(summary="Get venue by ID")
def get_venue(venue_id):
    v = repo.get_venue(venue_id)
    if not v:
        raise NotFoundError("Venue not found")
    return _venue_pub(v)


@bp.post("/venues")
@bp.input(VenueCreateSchema)
@jwt_required()
@bp.doc(summary="Create a venue (auth user becomes owner)")
def create_venue(json_data):
    user_id = get_jwt_identity()
    v = repo.create_venue(owner_id=user_id, **json_data)
    _grant_venue_owner_role(user_id)
    return _venue_pub(v), 201


@bp.patch("/venues/<uuid:venue_id>")
@bp.input(VenueUpdateSchema)
@jwt_required()
@bp.doc(summary="Update venue (owner only)")
def update_venue(venue_id, json_data):
    v = repo.get_venue(venue_id)
    if not v:
        raise NotFoundError("Venue not found")
    if str(v.owner_id) != str(get_jwt_identity()):
        raise ForbiddenError("Not the venue owner")
    v = repo.update_venue(venue_id, json_data)
    return _venue_pub(v)


@bp.delete("/venues/<uuid:venue_id>")
@jwt_required()
@bp.doc(summary="Soft-delete venue (owner only)")
def delete_venue(venue_id):
    v = repo.get_venue(venue_id)
    if not v:
        raise NotFoundError("Venue not found")
    if str(v.owner_id) != str(get_jwt_identity()):
        raise ForbiddenError("Not the venue owner")
    repo.soft_delete_venue(venue_id)
    return "", 204


# ── Fields ────────────────────────────────────────────────────────
@bp.get("/venues/<uuid:venue_id>/fields")
@bp.doc(summary="List fields in a venue")
def list_fields(venue_id):
    if not repo.get_venue(venue_id):
        raise NotFoundError("Venue not found")
    return {"items": [_field_pub(f) for f in repo.list_fields(venue_id)]}


@bp.post("/venues/<uuid:venue_id>/fields")
@bp.input(FieldCreateSchema)
@jwt_required()
@bp.doc(summary="Add a field to a venue (owner only)")
def create_field(venue_id, json_data):
    v = repo.get_venue(venue_id)
    if not v:
        raise NotFoundError("Venue not found")
    if str(v.owner_id) != str(get_jwt_identity()):
        raise ForbiddenError("Not the venue owner")
    f = repo.create_field(venue_id=venue_id, owner_id=get_jwt_identity(), **json_data)
    return _field_pub(f), 201


@bp.patch("/fields/<uuid:field_id>")
@bp.input(FieldUpdateSchema)
@jwt_required()
@bp.doc(summary="Update a field (venue owner only)")
def update_field(field_id, json_data):
    f = repo.get_field(field_id)
    if not f:
        raise NotFoundError("Field not found")
    v = repo.get_venue(f.venue_id)
    if not v or str(v.owner_id) != str(get_jwt_identity()):
        raise ForbiddenError("Not the venue owner")
    f = repo.update_field(field_id, json_data)
    return _field_pub(f)


@bp.delete("/fields/<uuid:field_id>")
@jwt_required()
@bp.doc(summary="Soft-delete a field (venue owner only)")
def delete_field(field_id):
    f = repo.get_field(field_id)
    if not f:
        raise NotFoundError("Field not found")
    v = repo.get_venue(f.venue_id)
    if not v or str(v.owner_id) != str(get_jwt_identity()):
        raise ForbiddenError("Not the venue owner")
    repo.soft_delete_field(field_id)
    return "", 204


# ── Slots ─────────────────────────────────────────────────────────
@bp.get("/fields/<uuid:field_id>/slots")
@bp.doc(summary="List field availability slots")
def list_slots(field_id):
    if not repo.get_field(field_id):
        raise NotFoundError("Field not found")
    return {"items": [_slot_pub(s) for s in repo.list_slots(field_id)]}


@bp.post("/fields/<uuid:field_id>/slots")
@bp.input(SlotCreateSchema)
@jwt_required()
@bp.doc(summary="Add a slot to a field (venue owner only)")
def create_slot(field_id, json_data):
    f = repo.get_field(field_id)
    if not f:
        raise NotFoundError("Field not found")
    v = repo.get_venue(f.venue_id)
    if not v or str(v.owner_id) != str(get_jwt_identity()):
        raise ForbiddenError("Not the venue owner")
    try:
        start = dtime.fromisoformat(json_data["start_time"])
        end = dtime.fromisoformat(json_data["end_time"])
    except ValueError as e:
        raise ValidationError("Invalid time format (expected HH:MM or HH:MM:SS)") from e
    if start >= end:
        raise ValidationError("start_time must be before end_time",
                               details={"end_time": ["must be after start_time"]})
    s = repo.create_slot(field_id, json_data["day_of_week"], start, end, json_data.get("is_active", True))
    return _slot_pub(s), 201


@bp.delete("/slots/<uuid:slot_id>")
@jwt_required()
@bp.doc(summary="Delete a field slot (venue owner only)")
def delete_slot(slot_id):
    from app.models.field_slot import FieldSlot
    s = db.session.get(FieldSlot, slot_id)
    if not s:
        raise NotFoundError("Slot not found")
    f = repo.get_field(s.field_id)
    v = repo.get_venue(f.venue_id) if f else None
    if not v or str(v.owner_id) != str(get_jwt_identity()):
        raise ForbiddenError("Not the venue owner")
    repo.delete_slot(slot_id)
    return "", 204


def _grant_venue_owner_role(user_id):
    user = db.session.query(User).filter_by(id=user_id).first()
    if not user:
        return
    role = db.session.query(Role).filter_by(name="venue_owner").first()
    if role and role not in user.roles:
        user.roles.append(role)
        db.session.commit()
