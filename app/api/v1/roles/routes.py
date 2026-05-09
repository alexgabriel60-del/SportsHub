from apiflask import APIBlueprint
from flask_jwt_extended import jwt_required

from app.core.errors import ConflictError, NotFoundError
from app.core.security import require_roles
from app.extensions import db
from app.models.role import Role
from app.models.user import User

bp = APIBlueprint("roles", __name__, tag="Roles")


@bp.get("")
@jwt_required()
@require_roles("admin")
@bp.doc(summary="List all roles (admin only)")
def list_roles():
    roles = db.session.query(Role).all()
    return {"items": [{"id": r.id, "name": r.name, "description": r.description} for r in roles]}


@bp.post("/users/<uuid:user_id>/roles/<string:role_name>")
@jwt_required()
@require_roles("admin")
@bp.doc(summary="Assign a role to a user (admin only)")
def assign_role(user_id, role_name):
    user = db.session.query(User).filter_by(id=user_id).first()
    if not user:
        raise NotFoundError("User not found")
    role = db.session.query(Role).filter_by(name=role_name).first()
    if not role:
        raise NotFoundError(f"Role '{role_name}' not found")
    if role in user.roles:
        raise ConflictError("User already has this role")
    user.roles.append(role)
    db.session.commit()
    return {"ok": True, "roles": [r.name for r in user.roles]}


@bp.delete("/users/<uuid:user_id>/roles/<string:role_name>")
@jwt_required()
@require_roles("admin")
@bp.doc(summary="Revoke a role from a user (admin only)")
def revoke_role(user_id, role_name):
    user = db.session.query(User).filter_by(id=user_id).first()
    if not user:
        raise NotFoundError("User not found")
    role = db.session.query(Role).filter_by(name=role_name).first()
    if not role or role not in user.roles:
        raise NotFoundError("User does not have this role")
    user.roles.remove(role)
    db.session.commit()
    return {"ok": True, "roles": [r.name for r in user.roles]}
