from apiflask import APIBlueprint
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.api.v1.teams import repository as repo
from app.api.v1.teams import service
from app.api.v1.teams.schemas import (
    JoinRequestSchema,
    TeamCreateSchema,
    TeamQuerySchema,
    TeamUpdateSchema,
)
from app.core.errors import ForbiddenError, NotFoundError
from app.core.pagination import paginate_response
from app.extensions import db

bp = APIBlueprint("teams", __name__, tag="Teams")


def _team_pub(t):
    return {
        "id": str(t.id), "name": t.name, "sport_id": t.sport_id,
        "captain_id": str(t.captain_id), "skill_level": t.skill_level,
        "description": t.description,
    }


def _member_pub(m):
    return {"user_id": str(m.user_id), "joined_at": m.joined_at.isoformat(), "role_in_team": m.role_in_team}


def _req_pub(r):
    return {
        "id": str(r.id), "team_id": str(r.team_id), "user_id": str(r.user_id),
        "status": r.status, "message": r.message,
        "created_at": r.created_at.isoformat() if r.created_at else None,
    }


@bp.get("")
@bp.input(TeamQuerySchema, location="query")
@bp.doc(summary="List teams with optional sport/search filter")
def list_teams(query_data):
    items, total = repo.list_teams(**query_data)
    return paginate_response(
        items=[_team_pub(t) for t in items],
        page=query_data["page"], per_page=query_data["per_page"], total=total,
    )


@bp.get("/<uuid:team_id>")
@bp.doc(summary="Get team by ID including members")
def get_team(team_id):
    t = repo.get_team(team_id)
    if not t:
        raise NotFoundError("Team not found")
    pub = _team_pub(t)
    pub["members"] = [_member_pub(m) for m in repo.list_members(team_id)]
    return pub


@bp.post("")
@bp.input(TeamCreateSchema)
@jwt_required()
@bp.doc(summary="Create a team (creator becomes captain)")
def create_team(json_data):
    t = service.create_team(captain_id=get_jwt_identity(), **json_data)
    return _team_pub(t), 201


@bp.patch("/<uuid:team_id>")
@bp.input(TeamUpdateSchema)
@jwt_required()
@bp.doc(summary="Update team info (captain only)")
def update_team(team_id, json_data):
    t = repo.get_team(team_id)
    if not t:
        raise NotFoundError("Team not found")
    if str(t.captain_id) != str(get_jwt_identity()):
        raise ForbiddenError("Not the captain")
    for k, v in json_data.items():
        if v is not None:
            setattr(t, k, v)
    db.session.commit()
    return _team_pub(t)


@bp.delete("/<uuid:team_id>")
@jwt_required()
@bp.doc(summary="Soft-delete a team (captain only)")
def delete_team(team_id):
    t = repo.get_team(team_id)
    if not t:
        raise NotFoundError("Team not found")
    if str(t.captain_id) != str(get_jwt_identity()):
        raise ForbiddenError("Not the captain")
    t.soft_delete()
    db.session.commit()
    return "", 204


@bp.post("/<uuid:team_id>/join-requests")
@bp.input(JoinRequestSchema)
@jwt_required()
@bp.doc(summary="Request to join a team")
def request_join(team_id, json_data):
    req = service.request_join(team_id=team_id, user_id=get_jwt_identity(), **json_data)
    return _req_pub(req), 201


@bp.get("/<uuid:team_id>/join-requests")
@jwt_required()
@bp.doc(summary="List pending join requests (captain only)")
def list_join_requests(team_id):
    t = repo.get_team(team_id)
    if not t:
        raise NotFoundError("Team not found")
    if str(t.captain_id) != str(get_jwt_identity()):
        raise ForbiddenError("Not the captain")
    return {"items": [_req_pub(r) for r in repo.list_pending_requests(team_id)]}


@bp.post("/<uuid:team_id>/join-requests/<uuid:request_id>/approve")
@jwt_required()
@bp.doc(summary="Approve a join request (captain only)")
def approve(team_id, request_id):
    service.approve_request(request_id=request_id, captain_id=get_jwt_identity())
    return {"ok": True}


@bp.post("/<uuid:team_id>/join-requests/<uuid:request_id>/reject")
@jwt_required()
@bp.doc(summary="Reject a join request (captain only)")
def reject(team_id, request_id):
    service.reject_request(request_id=request_id, captain_id=get_jwt_identity())
    return {"ok": True}


@bp.delete("/<uuid:team_id>/members/<uuid:user_id>")
@jwt_required()
@bp.doc(summary="Remove a member or leave the team")
def remove_member(team_id, user_id):
    current = get_jwt_identity()
    t = repo.get_team(team_id)
    if not t:
        raise NotFoundError("Team not found")
    if str(current) != str(user_id) and str(t.captain_id) != str(current):
        raise ForbiddenError("Cannot remove this member")
    service.leave_team(team_id=team_id, user_id=user_id)
    return "", 204
