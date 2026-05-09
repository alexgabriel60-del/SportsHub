from apiflask import APIBlueprint
from flask_jwt_extended import jwt_required

from app.api.v1.sports import repository as repo
from app.api.v1.sports.schemas import SportCreateSchema, SportSchema, SportUpdateSchema
from app.core.errors import NotFoundError
from app.core.security import require_roles

bp = APIBlueprint("sports", __name__, tag="Sports")


def _pub(s):
    return {"id": s.id, "name": s.name, "icon_url": s.icon_url, "default_team_size": s.default_team_size}


@bp.get("")
@bp.doc(summary="List all sports")
def list_sports():
    return {"items": [_pub(s) for s in repo.list_sports()]}


@bp.get("/<int:sport_id>")
@bp.output(SportSchema)
@bp.doc(summary="Get a sport by ID")
def get_sport(sport_id):
    s = repo.get_sport(sport_id)
    if not s:
        raise NotFoundError("Sport not found")
    return _pub(s)


@bp.post("")
@bp.input(SportCreateSchema)
@bp.output(SportSchema, status_code=201)
@jwt_required()
@require_roles("admin")
@bp.doc(summary="Create a sport (admin only)")
def create_sport(json_data):
    s = repo.create_sport(**json_data)
    return _pub(s)


@bp.patch("/<int:sport_id>")
@bp.input(SportUpdateSchema)
@bp.output(SportSchema)
@jwt_required()
@require_roles("admin")
@bp.doc(summary="Update a sport (admin only)")
def update_sport(sport_id, json_data):
    s = repo.update_sport(sport_id, json_data)
    if not s:
        raise NotFoundError("Sport not found")
    return _pub(s)


@bp.delete("/<int:sport_id>")
@jwt_required()
@require_roles("admin")
@bp.doc(summary="Delete a sport (admin only)")
def delete_sport(sport_id):
    if not repo.delete_sport(sport_id):
        raise NotFoundError("Sport not found")
    return "", 204
