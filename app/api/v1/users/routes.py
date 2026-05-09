from apiflask import APIBlueprint
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.api.v1.users import repository as repo
from app.api.v1.users import service
from app.api.v1.users.schemas import (
    ChangePasswordSchema,
    UserListQuerySchema,
    UserPublicSchema,
    UserUpdateSchema,
)
from app.core.errors import ForbiddenError, NotFoundError
from app.core.pagination import paginate_response

bp = APIBlueprint("users", __name__, tag="Users")


def _public(u):
    return {
        "id": str(u.id),
        "email": u.email,
        "full_name": u.full_name,
        "phone": u.phone,
        "avatar_url": u.avatar_url,
        "skill_level": u.skill_level,
        "roles": [r.name for r in u.roles],
    }


@bp.get("")
@bp.input(UserListQuerySchema, location="query")
@bp.doc(summary="List users with optional search and pagination")
@jwt_required()
def list_users(query_data):
    items, total = repo.list_users(**query_data)
    return paginate_response(
        items=[_public(u) for u in items],
        page=query_data["page"],
        per_page=query_data["per_page"],
        total=total,
    )


@bp.get("/<uuid:user_id>")
@bp.output(UserPublicSchema)
@jwt_required()
@bp.doc(summary="Get a user by ID")
def get_user(user_id):
    u = repo.get_user(user_id)
    if not u:
        raise NotFoundError("User not found")
    return _public(u)


@bp.patch("/<uuid:user_id>")
@bp.input(UserUpdateSchema)
@bp.output(UserPublicSchema)
@jwt_required()
@bp.doc(summary="Update own profile")
def update_user(user_id, json_data):
    if str(user_id) != str(get_jwt_identity()):
        raise ForbiddenError("Cannot edit another user's profile")
    u = service.update_profile(user_id, json_data)
    return _public(u)


@bp.post("/<uuid:user_id>/change-password")
@bp.input(ChangePasswordSchema)
@jwt_required()
@bp.doc(summary="Change own password")
def change_password(user_id, json_data):
    if str(user_id) != str(get_jwt_identity()):
        raise ForbiddenError("Cannot change another user's password")
    service.change_password(user_id, **json_data)
    return "", 204


@bp.delete("/<uuid:user_id>")
@jwt_required()
@bp.doc(summary="Soft-delete own account")
def delete_user(user_id):
    if str(user_id) != str(get_jwt_identity()):
        raise ForbiddenError("Cannot delete another user")
    service.soft_delete(user_id)
    return "", 204
