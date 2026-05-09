import uuid
from datetime import datetime

from sqlalchemy import and_, select
from sqlalchemy.exc import IntegrityError

from app.core.errors import ConflictError, ForbiddenError, NotFoundError, ValidationError
from app.extensions import db
from app.models.booking import Booking
from app.models.field import Field


def create_booking(*, user_id, field_id, start_at: datetime, end_at: datetime) -> Booking:
    if start_at >= end_at:
        raise ValidationError("start_at must be before end_at",
                               details={"end_at": ["must be after start_at"]})

    field_uuid = uuid.UUID(str(field_id)) if not isinstance(field_id, uuid.UUID) else field_id

    with db.session.begin_nested():
        field = db.session.execute(
            select(Field).where(Field.id == field_uuid, Field.deleted_at.is_(None)).with_for_update()
        ).scalar_one_or_none()
        if not field:
            raise NotFoundError("Field not found")

        clash = db.session.execute(
            select(Booking).where(
                and_(
                    Booking.field_id == field_uuid,
                    Booking.status != "cancelled",
                    Booking.start_at < end_at,
                    Booking.end_at > start_at,
                )
            ).limit(1)
        ).scalar_one_or_none()
        if clash:
            raise ConflictError("Time slot conflicts with an existing booking",
                                details={"conflict_with": str(clash.id)})

        booking = Booking(
            user_id=user_id,
            field_id=field_uuid,
            start_at=start_at,
            end_at=end_at,
            status="confirmed",
            price_total=_price(field, start_at, end_at),
            created_by_id=user_id,
            updated_by_id=user_id,
        )
        db.session.add(booking)
        try:
            db.session.flush()
        except IntegrityError as e:
            db.session.rollback()
            if "ex_bookings_no_overlap" in str(e.orig):
                raise ConflictError("Time slot conflicts with an existing booking") from e
            raise

    db.session.commit()
    return booking


def cancel_booking(*, user_id, booking_id) -> Booking:
    b = db.session.get(Booking, booking_id)
    if not b:
        raise NotFoundError("Booking not found")
    if str(b.user_id) != str(user_id):
        raise ForbiddenError("Not your booking")
    b.status = "cancelled"
    db.session.commit()
    return b


def _price(field, start_at, end_at) -> float:
    hours = (end_at - start_at).total_seconds() / 3600.0
    return float(field.price_per_hour or 0) * hours
