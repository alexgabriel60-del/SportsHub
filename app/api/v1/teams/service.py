from datetime import UTC, datetime

from app.api.v1.teams import repository as repo
from app.core.errors import ConflictError, ForbiddenError, NotFoundError
from app.extensions import db
from app.models.role import Role
from app.models.team import Team
from app.models.team_join_request import TeamJoinRequest
from app.models.user import User


def create_team(*, captain_id, name, sport_id, skill_level=None, description=None) -> Team:
    t = Team(name=name, sport_id=sport_id, captain_id=captain_id,
             skill_level=skill_level, description=description)
    db.session.add(t)
    db.session.flush()
    repo.add_member(t.id, captain_id, role_in_team="captain")
    _grant_captain_role(captain_id)
    db.session.commit()
    return t


def request_join(*, team_id, user_id, message=None) -> TeamJoinRequest:
    team = repo.get_team(team_id)
    if not team:
        raise NotFoundError("Team not found")
    if repo.get_member(team_id, user_id):
        raise ConflictError("Already a member of this team")
    if repo.get_pending_request(team_id, user_id):
        raise ConflictError("Join request already pending")
    req = TeamJoinRequest(team_id=team_id, user_id=user_id, message=message)
    db.session.add(req)
    db.session.commit()
    return req


def approve_request(*, request_id, captain_id):
    req = repo.get_join_request(request_id)
    if not req or req.status != "pending":
        raise NotFoundError("Pending request not found")
    team = repo.get_team(req.team_id)
    if not team or str(team.captain_id) != str(captain_id):
        raise ForbiddenError("Not the captain")
    req.status = "accepted"
    req.decided_at = datetime.now(UTC)
    repo.add_member(req.team_id, req.user_id)
    db.session.commit()


def reject_request(*, request_id, captain_id):
    req = repo.get_join_request(request_id)
    if not req or req.status != "pending":
        raise NotFoundError("Pending request not found")
    team = repo.get_team(req.team_id)
    if not team or str(team.captain_id) != str(captain_id):
        raise ForbiddenError("Not the captain")
    req.status = "rejected"
    req.decided_at = datetime.now(UTC)
    db.session.commit()


def leave_team(*, team_id, user_id):
    team = repo.get_team(team_id)
    if not team:
        raise NotFoundError("Team not found")
    if str(team.captain_id) == str(user_id):
        raise ConflictError("Transfer captaincy before leaving")
    if not repo.remove_member(team_id, user_id):
        raise NotFoundError("Not a member")
    db.session.commit()


def _grant_captain_role(user_id):
    user = db.session.query(User).filter_by(id=user_id).first()
    if not user:
        return
    role = db.session.query(Role).filter_by(name="team_captain").first()
    if role and role not in user.roles:
        user.roles.append(role)
