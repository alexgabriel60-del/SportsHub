from apiflask import Schema
from apiflask.fields import Integer, String
from apiflask.validators import Length, Range


class SportSchema(Schema):
    id = Integer()
    name = String()
    icon_url = String()
    default_team_size = Integer()


class SportCreateSchema(Schema):
    name = String(required=True, validate=Length(min=2, max=64))
    icon_url = String(validate=Length(max=512))
    default_team_size = Integer(load_default=11, validate=Range(min=1, max=50))


class SportUpdateSchema(Schema):
    name = String(validate=Length(min=2, max=64))
    icon_url = String(validate=Length(max=512))
    default_team_size = Integer(validate=Range(min=1, max=50))
