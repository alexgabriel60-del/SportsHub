import uuid

from apiflask import APIBlueprint
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.api.v1.matches import repository as repo
from app.api.v1.matches.schemas import (
    MatchCreateSchema,
    MatchmakingQuerySchema,
    MatchQuerySchema,
    MatchStatusSchema,
)
from app.auth.repository import get_user_by_id
from app.core.errors import ConflictError, ForbiddenError, NotFoundError, ValidationError
from app.core.pagination import paginate_response
from app.extensions import db
from app.models.match import Match
from app.models.match_participant import MatchParticipant

bp = APIBlueprint("matches", __name__, tag="Matches")

_ALLOWED_TRANSITIONS = {
    "scheduled": {"in_progress", "cancelled"},
    "in_progress": {"completed", "cancelled"},
    "completed": set(),
    "cancelled": set(),
}


def _pub(m):
    return {
        "id": str(m.id), "sport_id": m.sport_id,
        "field_id": str(m.field_id) if m.field_id else None,
        "scheduled_at": m.scheduled_at.isoformat(),
        "duration_minutes": m.duration_minutes,
        "status": m.status, "match_type": m.match_type,
        "max_players": m.max_players,
        "participants": [
            {"user_id": str(p.user_id), "team_id": str(p.team_id) if p.team_id else None,
             "attended": p.attended}
            for p in m.participants
        ],
    }


@bp.get("/matchmaking")
@bp.input(MatchmakingQuerySchema, location="query")
@jwt_required()
@bp.doc(summary="Get personalized match recommendations")
def matchmaking(query_data):
    from app.api.v1.matches.matchmaking import find_matches
    user = get_user_by_id(get_jwt_identity())
    results = find_matches(user=user, **query_data)
    return {"items": [{"score": round(s, 4), "match": _pub(m)} for s, m in results]}


@bp.get("")
@bp.input(MatchQuerySchema, location="query")
@bp.doc(summary="List matches with optional filters")
def list_matches(query_data):
    items, total = repo.list_matches(**query_data)
    return paginate_response(
        items=[_pub(m) for m in items],
        page=query_data["page"], per_page=query_data["per_page"], total=total,
    )


@bp.get("/<uuid:match_id>")
@bp.doc(summary="Get match details including participants")
def get_match(match_id):
    m = repo.get_match(match_id)
    if not m:
        raise NotFoundError("Match not found")
    return _pub(m)


@bp.post("")
@bp.input(MatchCreateSchema)
@jwt_required()
@bp.doc(summary="Create a new match")
def create_match(json_data):
    user_id = get_jwt_identity()
    field_id = json_data.pop("field_id", None)
    if field_id:
        field_id = uuid.UUID(field_id)
    m = Match(field_id=field_id, created_by_id=user_id, **json_data)
    db.session.add(m)
    db.session.flush()
    db.session.add(MatchParticipant(match_id=m.id, user_id=user_id))
    db.session.commit()
    return _pub(m), 201


@bp.post("/<uuid:match_id>/join")
@jwt_required()
@bp.doc(summary="Join a match")
def join_match(match_id):
    m = repo.get_match(match_id)
    if not m:
        raise NotFoundError("Match not found")
    if m.status != "scheduled":
        raise ConflictError("Match is not open for joining")
    user_id = get_jwt_identity()
    if repo.get_participant(match_id, user_id):
        raise ConflictError("Already joined this match")
    if repo.count_participants(match_id) >= m.max_players:
        raise ConflictError("Match is full")
    db.session.add(MatchParticipant(match_id=match_id, user_id=user_id))
    db.session.commit()
    return _pub(m)


@bp.post("/<uuid:match_id>/leave")
@jwt_required()
@bp.doc(summary="Leave a match")
def leave_match(match_id):
    user_id = get_jwt_identity()
    p = repo.get_participant(match_id, user_id)
    if not p:
        raise NotFoundError("Not a participant")
    db.session.delete(p)
    db.session.commit()
    return "", 204


@bp.patch("/<uuid:match_id>/status")
@bp.input(MatchStatusSchema)
@jwt_required()
@bp.doc(summary="Update match status (creator or admin)")
def update_status(match_id, json_data):
    from flask_jwt_extended import get_jwt
    m = repo.get_match(match_id)
    if not m:
        raise NotFoundError("Match not found")
    claims = get_jwt()
    is_admin = "admin" in claims.get("roles", [])
    if not is_admin and str(m.created_by_id) != str(get_jwt_identity()):
        raise ForbiddenError("Not the match creator")
    new_status = json_data["status"]
    if new_status not in _ALLOWED_TRANSITIONS.get(m.status, set()):
        raise ValidationError(
            f"Cannot transition from '{m.status}' to '{new_status}'",
            details={"status": [f"allowed: {list(_ALLOWED_TRANSITIONS[m.status])}"]},
        )
    m.status = new_status
    db.session.commit()
    return _pub(m)
