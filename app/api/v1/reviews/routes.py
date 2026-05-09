from apiflask import APIBlueprint
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.api.v1.reviews import service
from app.api.v1.reviews.schemas import (
    ReviewQuerySchema,
    UserReviewCreateSchema,
    VenueReviewCreateSchema,
)
from app.core.pagination import paginate_response

bp = APIBlueprint("reviews", __name__, tag="Reviews")


def _pub(r):
    return {
        "id": str(r.id),
        "reviewer_id": str(r.reviewer_id),
        "target_user_id": str(r.target_user_id) if r.target_user_id else None,
        "target_venue_id": str(r.target_venue_id) if r.target_venue_id else None,
        "match_id": str(r.match_id) if r.match_id else None,
        "rating": r.rating, "comment": r.comment,
        "created_at": r.created_at.isoformat() if r.created_at else None,
    }


@bp.post("/users")
@bp.input(UserReviewCreateSchema)
@jwt_required()
@bp.doc(summary="Review a user (must share a completed match)")
def review_user(json_data):
    r = service.create_user_review(reviewer_id=get_jwt_identity(), **json_data)
    return _pub(r), 201


@bp.post("/venues")
@bp.input(VenueReviewCreateSchema)
@jwt_required()
@bp.doc(summary="Review a venue (must have completed booking there)")
def review_venue(json_data):
    r = service.create_venue_review(reviewer_id=get_jwt_identity(), **json_data)
    return _pub(r), 201


@bp.get("/users/<uuid:user_id>")
@bp.input(ReviewQuerySchema, location="query")
@bp.doc(summary="List reviews for a user with average rating")
def list_user_reviews(user_id, query_data):
    items, total, avg = service.list_for_user(user_id, **query_data)
    result = paginate_response(items=[_pub(r) for r in items], total=total, **query_data)
    result["average_rating"] = round(avg, 2) if avg else None
    return result


@bp.get("/venues/<uuid:venue_id>")
@bp.input(ReviewQuerySchema, location="query")
@bp.doc(summary="List reviews for a venue with average rating")
def list_venue_reviews(venue_id, query_data):
    items, total, avg = service.list_for_venue(venue_id, **query_data)
    result = paginate_response(items=[_pub(r) for r in items], total=total, **query_data)
    result["average_rating"] = round(avg, 2) if avg else None
    return result
