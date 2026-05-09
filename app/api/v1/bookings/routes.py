from apiflask import APIBlueprint
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.api.v1.bookings import repository as repo
from app.api.v1.bookings import service
from app.api.v1.bookings.schemas import (
    BookingCreateSchema,
    BookingQuerySchema,
    FieldBookingQuerySchema,
)
from app.core.pagination import paginate_response

bp = APIBlueprint("bookings", __name__, tag="Bookings")


def _pub(b):
    return {
        "id": str(b.id),
        "field_id": str(b.field_id),
        "user_id": str(b.user_id),
        "start_at": b.start_at.isoformat(),
        "end_at": b.end_at.isoformat(),
        "status": b.status,
        "price_total": float(b.price_total),
    }


@bp.post("")
@bp.input(BookingCreateSchema)
@jwt_required()
@bp.doc(summary="Create a booking (overlap-protected)")
def create_booking(json_data):
    b = service.create_booking(user_id=get_jwt_identity(), **json_data)
    return _pub(b), 201


@bp.get("/me")
@bp.input(BookingQuerySchema, location="query")
@jwt_required()
@bp.doc(summary="List my bookings")
def list_my(query_data):
    items, total = repo.list_my_bookings(get_jwt_identity(), **query_data)
    return paginate_response(items=[_pub(b) for b in items], total=total, **query_data)


@bp.get("/fields/<uuid:field_id>")
@bp.input(FieldBookingQuerySchema, location="query")
@bp.doc(summary="List bookings for a field")
def list_by_field(field_id, query_data):
    items, total = repo.list_field_bookings(field_id, **query_data)
    return paginate_response(
        items=[_pub(b) for b in items],
        page=query_data["page"], per_page=query_data["per_page"], total=total,
    )


@bp.post("/<uuid:booking_id>/cancel")
@jwt_required()
@bp.doc(summary="Cancel a booking (owner only)")
def cancel(booking_id):
    b = service.cancel_booking(user_id=get_jwt_identity(), booking_id=booking_id)
    return _pub(b)
