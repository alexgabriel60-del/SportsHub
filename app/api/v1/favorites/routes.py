import uuid

from apiflask import APIBlueprint, Schema
from apiflask.fields import String
from apiflask.validators import OneOf
from flask_jwt_extended import get_jwt_identity, jwt_required
from sqlalchemy.exc import IntegrityError

from app.core.errors import ConflictError, NotFoundError
from app.extensions import db
from app.models.favorite import Favorite

bp = APIBlueprint("favorites", __name__, tag="Favorites")


class FavoriteCreateSchema(Schema):
    target_type = String(required=True, validate=OneOf(["venue", "team", "field"]))
    target_id = String(required=True)


def _pub(f):
    return {"id": f.id, "target_type": f.target_type, "target_id": str(f.target_id),
            "created_at": f.created_at.isoformat()}


@bp.post("")
@bp.input(FavoriteCreateSchema)
@jwt_required()
@bp.doc(summary="Add a favorite")
def add_favorite(json_data):
    user_id = get_jwt_identity()
    target_id = uuid.UUID(json_data["target_id"])
    fav = Favorite(user_id=user_id, target_type=json_data["target_type"], target_id=target_id)
    db.session.add(fav)
    try:
        db.session.commit()
    except IntegrityError as e:
        db.session.rollback()
        raise ConflictError("Already in favorites") from e
    return _pub(fav), 201


@bp.delete("/<int:fav_id>")
@jwt_required()
@bp.doc(summary="Remove a favorite")
def remove_favorite(fav_id):
    f = db.session.get(Favorite, fav_id)
    if not f or str(f.user_id) != str(get_jwt_identity()):
        raise NotFoundError("Favorite not found")
    db.session.delete(f)
    db.session.commit()
    return "", 204


@bp.get("/me")
@jwt_required()
@bp.doc(summary="List my favorites")
def list_my():
    user_id = get_jwt_identity()
    items = db.session.query(Favorite).filter_by(user_id=user_id).order_by(Favorite.created_at.desc()).all()
    return {"items": [_pub(f) for f in items]}
