from apiflask import Schema
from apiflask.fields import Float, Integer, String
from apiflask.validators import Length, Range


class TeamCreateSchema(Schema):
    name = String(required=True, validate=Length(min=2, max=255))
    sport_id = Integer(required=True)
    skill_level = Float(validate=Range(min=1.0, max=5.0))
    description = String()


class TeamUpdateSchema(Schema):
    name = String(validate=Length(min=2, max=255))
    skill_level = Float(validate=Range(min=1.0, max=5.0))
    description = String()


class TeamQuerySchema(Schema):
    page = Integer(load_default=1)
    per_page = Integer(load_default=20, validate=Range(min=1, max=100))
    sport_id = Integer(load_default=None)
    search = String(load_default=None)


class JoinRequestSchema(Schema):
    message = String(validate=Length(max=500))
