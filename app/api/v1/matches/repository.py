from app.extensions import db
from app.models.match import Match
from app.models.match_participant import MatchParticipant


def list_matches(*, page, per_page, sport_id=None, status=None):
    q = db.session.query(Match)
    if sport_id:
        q = q.filter(Match.sport_id == sport_id)
    if status:
        q = q.filter(Match.status == status)
    total = q.count()
    items = q.order_by(Match.scheduled_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return items, total


def get_match(match_id) -> Match | None:
    return db.session.get(Match, match_id)


def get_participant(match_id, user_id) -> MatchParticipant | None:
    return db.session.query(MatchParticipant).filter_by(match_id=match_id, user_id=user_id).first()


def count_participants(match_id) -> int:
    return db.session.query(MatchParticipant).filter_by(match_id=match_id).count()
