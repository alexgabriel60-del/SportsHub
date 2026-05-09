from apiflask import APIBlueprint
from flask import request
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required

from app.auth import service
from app.auth.repository import get_user_by_id
from app.auth.schemas import LoginSchema, RegisterSchema, TokenPairSchema, UserPublicSchema
from app.extensions import limiter

bp = APIBlueprint("auth", __name__, tag="Auth")


def _user_public(user):
    return {
        "id": str(user.id),
        "email": user.email,
        "full_name": user.full_name,
        "phone": user.phone,
        "avatar_url": user.avatar_url,
        "skill_level": str(user.skill_level) if user.skill_level is not None else None,
        "roles": [r.name for r in user.roles],
    }


@bp.post("/register")
@bp.input(RegisterSchema)
@bp.output(UserPublicSchema, status_code=201)
@bp.doc(summary="Register a new user")
@limiter.limit("3/minute")
def register(json_data):
    user = service.register(**json_data)
    return _user_public(user)


@bp.post("/login")
@bp.input(LoginSchema)
@bp.output(TokenPairSchema)
@bp.doc(summary="Login and receive access + refresh tokens")
@limiter.limit("5/minute")
def login(json_data):
    user = service.authenticate(**json_data)
    return service.issue_token_pair(user, device_info=request.headers.get("User-Agent"))


@bp.post("/refresh")
@bp.output(TokenPairSchema)
@jwt_required(refresh=True)
@bp.doc(summary="Rotate refresh token for a new token pair")
def refresh():
    auth_header = request.headers.get("Authorization", "")
    refresh_jwt = auth_header.removeprefix("Bearer ").strip()
    return service.rotate_refresh(refresh_jwt=refresh_jwt)


@bp.post("/logout")
@jwt_required()
@bp.doc(summary="Logout — revoke refresh token and blocklist access token")
def logout():
    claims = get_jwt()
    body = request.get_json(silent=True) or {}
    service.logout(
        refresh_jwt=body.get("refresh_token"),
        access_jti=claims.get("jti"),
        access_exp=claims.get("exp"),
    )
    return "", 204


@bp.get("/me")
@bp.output(UserPublicSchema)
@jwt_required()
@bp.doc(summary="Get the authenticated user's profile")
def me():
    user = get_user_by_id(get_jwt_identity())
    return _user_public(user)
