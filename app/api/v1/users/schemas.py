from apiflask import Schema
from apiflask.fields import Email, Float, Integer, List, String
from apiflask.validators import Length, Range


class UserUpdateSchema(Schema):
    full_name = String(validate=Length(min=2, max=255))
    phone = String(validate=Length(max=32))
    avatar_url = String(validate=Length(max=512))
    skill_level = Float(validate=Range(min=1.0, max=5.0))
    lat = Float()
    lng = Float()


class ChangePasswordSchema(Schema):
    current_password = String(required=True, validate=Length(min=1))
    new_password = String(required=True, validate=Length(min=8, max=128))


class UserPublicSchema(Schema):
    id = String()
    email = Email()
    full_name = String()
    phone = String()
    avatar_url = String()
    skill_level = Float()
    roles = List(String())


class UserListQuerySchema(Schema):
    page = Integer(load_default=1)
    per_page = Integer(load_default=20, validate=Range(min=1, max=100))
    search = String(load_default=None)


class UserPageSchema(Schema):
    items = List(String())
    page = Integer()
    per_page = Integer()
    total = Integer()
    pages = Integer()
