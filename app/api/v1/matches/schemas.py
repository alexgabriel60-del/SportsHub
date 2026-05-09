from apiflask import Schema
from apiflask.fields import DateTime, Float, Integer, String
from apiflask.validators import OneOf, Range


class MatchCreateSchema(Schema):
    sport_id = Integer(required=True)
    field_id = String(load_default=None)
    scheduled_at = DateTime(required=True)
    duration_minutes = Integer(load_default=90, validate=Range(min=15, max=360))
    match_type = String(load_default="casual", validate=OneOf(["casual", "competitive"]))
    max_players = Integer(load_default=22, validate=Range(min=2, max=100))


class MatchStatusSchema(Schema):
    status = String(required=True, validate=OneOf(["scheduled", "in_progress", "completed", "cancelled"]))


class MatchQuerySchema(Schema):
    page = Integer(load_default=1)
    per_page = Integer(load_default=20, validate=Range(min=1, max=100))
    sport_id = Integer(load_default=None)
    status = String(load_default=None)


class MatchmakingQuerySchema(Schema):
    sport_id = Integer(load_default=None)
    max_distance_km = Float(load_default=None, validate=Range(min=0, max=500))
    time_from = DateTime(load_default=None, data_key="from")
    time_to = DateTime(load_default=None, data_key="to")
    limit = Integer(load_default=10, validate=Range(min=1, max=50))
