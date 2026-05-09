from app.extensions import db
from app.models.booking import Booking


def list_my_bookings(user_id, *, page, per_page):
    q = db.session.query(Booking).filter(Booking.user_id == user_id)
    total = q.count()
    items = q.order_by(Booking.start_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return items, total


def list_field_bookings(field_id, *, page, per_page, from_dt=None, to_dt=None):
    q = db.session.query(Booking).filter(Booking.field_id == field_id, Booking.status != "cancelled")
    if from_dt:
        q = q.filter(Booking.end_at >= from_dt)
    if to_dt:
        q = q.filter(Booking.start_at <= to_dt)
    total = q.count()
    items = q.order_by(Booking.start_at).offset((page - 1) * per_page).limit(per_page).all()
    return items, total


def get_booking(booking_id) -> Booking | None:
    return db.session.get(Booking, booking_id)
