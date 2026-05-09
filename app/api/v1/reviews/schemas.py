from apiflask import Schema
from apiflask.fields import Integer, String
from apiflask.validators import Length, Range


class UserReviewCreateSchema(Schema):
    target_user_id = String(required=True)
    match_id = String(required=True)
    rating = Integer(required=True, validate=Range(min=1, max=5))
    comment = String(validate=Length(max=2000))


class VenueReviewCreateSchema(Schema):
    target_venue_id = String(required=True)
    rating = Integer(required=True, validate=Range(min=1, max=5))
    comment = String(validate=Length(max=2000))


class ReviewQuerySchema(Schema):
    page = Integer(load_default=1)
    per_page = Integer(load_default=20)
