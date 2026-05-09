from apiflask import Schema
from apiflask.fields import Boolean, Float, Integer, String
from apiflask.validators import Length, Range


class VenueCreateSchema(Schema):
    name = String(required=True, validate=Length(min=2, max=255))
    address = String(required=True, validate=Length(min=2, max=512))
    lat = Float()
    lng = Float()
    description = String()


class VenueUpdateSchema(Schema):
    name = String(validate=Length(min=2, max=255))
    address = String(validate=Length(min=2, max=512))
    lat = Float()
    lng = Float()
    description = String()


class VenueQuerySchema(Schema):
    page = Integer(load_default=1)
    per_page = Integer(load_default=20, validate=Range(min=1, max=100))
    lat = Float(load_default=None)
    lng = Float(load_default=None)
    radius_km = Float(load_default=None)
    sport_id = Integer(load_default=None)
    search = String(load_default=None)


class FieldCreateSchema(Schema):
    sport_id = Integer(required=True)
    name = String(required=True, validate=Length(min=2, max=255))
    capacity = Integer(required=True, validate=Range(min=1, max=10000))
    price_per_hour = Float(load_default=0)
    surface_type = String(validate=Length(max=64))


class FieldUpdateSchema(Schema):
    name = String(validate=Length(min=2, max=255))
    capacity = Integer(validate=Range(min=1, max=10000))
    price_per_hour = Float()
    surface_type = String(validate=Length(max=64))


class SlotCreateSchema(Schema):
    day_of_week = Integer(required=True, validate=Range(min=0, max=6))
    start_time = String(required=True)
    end_time = String(required=True)
    is_active = Boolean(load_default=True)
