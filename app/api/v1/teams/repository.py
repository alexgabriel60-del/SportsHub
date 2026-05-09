from sqlalchemy import func

from app.extensions import db
from app.models.team import Team
from app.models.team_join_request import TeamJoinRequest
from app.models.team_member import TeamMember


def list_teams(*, page, per_page, sport_id=None, search=None):
    q = db.session.query(Team).filter(Team.deleted_at.is_(None))
    if sport_id:
        q = q.filter(Team.sport_id == sport_id)
    if search:
        like = f"%{search.lower()}%"
        q = q.filter(func.lower(Team.name).like(like))
    total = q.count()
    items = q.order_by(Team.name).offset((page - 1) * per_page).limit(per_page).all()
    return items, total


def get_team(team_id) -> Team | None:
    return db.session.query(Team).filter(Team.id == team_id, Team.deleted_at.is_(None)).first()


def get_member(team_id, user_id) -> TeamMember | None:
    return db.session.query(TeamMember).filter_by(team_id=team_id, user_id=user_id).first()


def list_members(team_id):
    return db.session.query(TeamMember).filter_by(team_id=team_id).all()


def add_member(team_id, user_id, role_in_team="member") -> TeamMember:
    m = TeamMember(team_id=team_id, user_id=user_id, role_in_team=role_in_team)
    db.session.add(m)
    return m


def remove_member(team_id, user_id) -> bool:
    m = get_member(team_id, user_id)
    if not m:
        return False
    db.session.delete(m)
    return True


def get_pending_request(team_id, user_id) -> TeamJoinRequest | None:
    return db.session.query(TeamJoinRequest).filter_by(
        team_id=team_id, user_id=user_id, status="pending"
    ).first()


def list_pending_requests(team_id):
    return db.session.query(TeamJoinRequest).filter_by(team_id=team_id, status="pending").all()


def get_join_request(request_id) -> TeamJoinRequest | None:
    return db.session.get(TeamJoinRequest, request_id)
