import uuid
from datetime import UTC, datetime

from sqlalchemy import and_, func, select

from app.core.errors import ConflictError, ForbiddenError, ValidationError
from app.extensions import db
from app.models.booking import Booking
from app.models.field import Field
from app.models.match import Match
from app.models.match_participant import MatchParticipant
from app.models.review import Review


def create_user_review(*, reviewer_id, target_user_id, match_id, rating, comment=None) -> Review:
    r_id = uuid.UUID(str(reviewer_id))
    t_id = uuid.UUID(str(target_user_id))
    m_id = uuid.UUID(str(match_id))

    if r_id == t_id:
        raise ValidationError("Cannot review yourself")

    rows = db.session.execute(
        select(MatchParticipant.user_id).where(
            and_(
                MatchParticipant.match_id == m_id,
                MatchParticipant.user_id.in_([r_id, t_id]),
            )
        )
    ).scalars().all()

    if set(str(x) for x in rows) != {str(r_id), str(t_id)}:
        raise ForbiddenError("Both users must have participated in the match")

    match = db.session.get(Match, m_id)
    if not match or match.status != "completed":
        raise ForbiddenError("Match must be completed")

    existing = db.session.execute(
        select(Review.id).where(
            and_(
                Review.reviewer_id == r_id,
                Review.target_user_id == t_id,
                Review.match_id == m_id,
                Review.deleted_at.is_(None),
            )
        )
    ).first()
    if existing:
        raise ConflictError("You already reviewed this user for this match")

    rev = Review(reviewer_id=r_id, target_user_id=t_id, match_id=m_id,
                 rating=rating, comment=comment)
    db.session.add(rev)
    db.session.commit()
    return rev


def create_venue_review(*, reviewer_id, target_venue_id, rating, comment=None) -> Review:
    r_id = uuid.UUID(str(reviewer_id))
    v_id = uuid.UUID(str(target_venue_id))

    eligible = db.session.execute(
        select(Booking.id)
        .join(Field, Booking.field_id == Field.id)
        .where(
            and_(
                Booking.user_id == r_id,
                Field.venue_id == v_id,
                Booking.status == "confirmed",
                Booking.end_at < datetime.now(UTC),
            )
        ).limit(1)
    ).first()
    if not eligible:
        raise ForbiddenError("Must have completed a booking at this venue first")

    rev = Review(reviewer_id=r_id, target_venue_id=v_id, rating=rating, comment=comment)
    db.session.add(rev)
    db.session.commit()
    return rev


def list_for_user(user_id, *, page, per_page):
    uid = uuid.UUID(str(user_id))
    q = db.session.query(Review).filter(
        Review.target_user_id == uid, Review.deleted_at.is_(None)
    )
    total = q.count()
    items = q.order_by(Review.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    avg = db.session.execute(
        select(func.avg(Review.rating)).where(
            Review.target_user_id == uid, Review.deleted_at.is_(None)
        )
    ).scalar()
    return items, total, float(avg) if avg else None


def list_for_venue(venue_id, *, page, per_page):
    vid = uuid.UUID(str(venue_id))
    q = db.session.query(Review).filter(
        Review.target_venue_id == vid, Review.deleted_at.is_(None)
    )
    total = q.count()
    items = q.order_by(Review.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    avg = db.session.execute(
        select(func.avg(Review.rating)).where(
            Review.target_venue_id == vid, Review.deleted_at.is_(None)
        )
    ).scalar()
    return items, total, float(avg) if avg else None
