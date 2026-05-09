from apiflask import Schema
from apiflask.fields import Email, List, String
from apiflask.validators import Length


class RegisterSchema(Schema):
    email = Email(required=True)
    password = String(required=True, validate=Length(min=8, max=128))
    full_name = String(required=True, validate=Length(min=2, max=255))
    phone = String(load_default=None, validate=Length(max=32))


class LoginSchema(Schema):
    email = Email(required=True)
    password = String(required=True, validate=Length(min=1))


class TokenPairSchema(Schema):
    access_token = String()
    refresh_token = String()


class RefreshSchema(Schema):
    refresh_token = String(required=True)


class UserPublicSchema(Schema):
    id = String()
    email = Email()
    full_name = String()
    phone = String()
    avatar_url = String()
    skill_level = String()
    roles = List(String())
