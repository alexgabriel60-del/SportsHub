from apiflask import Schema
from apiflask.fields import DateTime, Integer, String
from apiflask.validators import Range


class BookingCreateSchema(Schema):
    field_id = String(required=True)
    start_at = DateTime(required=True)
    end_at = DateTime(required=True)


class BookingQuerySchema(Schema):
    page = Integer(load_default=1)
    per_page = Integer(load_default=20, validate=Range(min=1, max=100))


class FieldBookingQuerySchema(Schema):
    from_dt = DateTime(load_default=None, data_key="from")
    to_dt = DateTime(load_default=None, data_key="to")
    page = Integer(load_default=1)
    per_page = Integer(load_default=20, validate=Range(min=1, max=100))
