from sqlalchemy import func, or_

from app.core.geo import haversine_km
from app.extensions import db
from app.models.field import Field
from app.models.field_slot import FieldSlot
from app.models.venue import Venue


def list_venues(*, page, per_page, lat=None, lng=None, radius_km=None, sport_id=None, search=None):
    q = db.session.query(Venue).filter(Venue.deleted_at.is_(None))
    if search:
        like = f"%{search.lower()}%"
        q = q.filter(or_(func.lower(Venue.name).like(like), func.lower(Venue.address).like(like)))
    if lat is not None and lng is not None and radius_km is not None:
        q = q.filter(Venue.lat.isnot(None), Venue.lng.isnot(None))
        q = q.filter(haversine_km(Venue.lat, Venue.lng, lat, lng) <= radius_km)
    if sport_id:
        q = q.join(Field, Field.venue_id == Venue.id).filter(
            Field.sport_id == sport_id, Field.deleted_at.is_(None)
        ).distinct()
    total = q.count()
    items = q.order_by(Venue.name).offset((page - 1) * per_page).limit(per_page).all()
    return items, total


def get_venue(venue_id) -> Venue | None:
    return db.session.query(Venue).filter(Venue.id == venue_id, Venue.deleted_at.is_(None)).first()


def create_venue(*, owner_id, **data) -> Venue:
    v = Venue(owner_id=owner_id, created_by_id=owner_id, **data)
    db.session.add(v)
    db.session.commit()
    return v


def update_venue(venue_id, data: dict) -> Venue | None:
    v = get_venue(venue_id)
    if not v:
        return None
    for k, val in data.items():
        if val is not None:
            setattr(v, k, val)
    db.session.commit()
    return v


def soft_delete_venue(venue_id) -> bool:
    v = get_venue(venue_id)
    if not v:
        return False
    v.soft_delete()
    db.session.commit()
    return True


def list_fields(venue_id):
    return db.session.query(Field).filter(Field.venue_id == venue_id, Field.deleted_at.is_(None)).all()


def get_field(field_id) -> Field | None:
    return db.session.query(Field).filter(Field.id == field_id, Field.deleted_at.is_(None)).first()


def create_field(*, venue_id, owner_id, **data) -> Field:
    f = Field(venue_id=venue_id, created_by_id=owner_id, **data)
    db.session.add(f)
    db.session.commit()
    return f


def update_field(field_id, data: dict) -> Field | None:
    f = get_field(field_id)
    if not f:
        return None
    for k, val in data.items():
        if val is not None:
            setattr(f, k, val)
    db.session.commit()
    return f


def soft_delete_field(field_id) -> bool:
    f = get_field(field_id)
    if not f:
        return False
    f.soft_delete()
    db.session.commit()
    return True


def list_slots(field_id):
    return db.session.query(FieldSlot).filter_by(field_id=field_id).all()


def create_slot(field_id, day_of_week, start_time, end_time, is_active=True) -> FieldSlot:
    s = FieldSlot(field_id=field_id, day_of_week=day_of_week,
                  start_time=start_time, end_time=end_time, is_active=is_active)
    db.session.add(s)
    db.session.commit()
    return s


def delete_slot(slot_id) -> bool:
    s = db.session.get(FieldSlot, slot_id)
    if not s:
        return False
    db.session.delete(s)
    db.session.commit()
    return True
