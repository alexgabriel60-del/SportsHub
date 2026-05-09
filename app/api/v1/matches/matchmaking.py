from datetime import UTC, datetime
from math import asin, cos, radians, sin, sqrt

from flask import current_app
from sqlalchemy import select

from app.extensions import db
from app.models.match import Match
from app.models.user import User


def find_matches(*, user: User, sport_id, max_distance_km, time_from, time_to, limit=10):
    q = (
        select(Match)
        .where(Match.status == "scheduled")
        .where(Match.scheduled_at >= (time_from or datetime.now(UTC)))
    )
    if sport_id:
        q = q.where(Match.sport_id == sport_id)
    if time_to:
        q = q.where(Match.scheduled_at <= time_to)

    candidates = list(db.session.execute(q).unique().scalars())

    cfg = current_app.config
    w_skill = cfg.get("MATCH_WEIGHT_SKILL", 0.5)
    w_dist = cfg.get("MATCH_WEIGHT_DISTANCE", 0.3)
    w_time = cfg.get("MATCH_WEIGHT_SCHEDULE", 0.2)

    scored = []
    for m in candidates:
        skill_score = _skill_score(user, m)
        dist_score, dist_km = _distance_score(user, m, max_distance_km)
        if max_distance_km and dist_km is not None and dist_km > max_distance_km:
            continue
        sched_score = _schedule_score(m, time_from)
        score = w_skill * skill_score + w_dist * dist_score + w_time * sched_score
        scored.append((score, m))

    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[:limit]


def _skill_score(user: User, match: Match) -> float:
    if user.skill_level is None:
        return 0.5
    skills = [
        p.user.skill_level
        for p in match.participants
        if p.user and p.user.skill_level is not None
    ]
    if not skills:
        return 1.0
    avg = sum(skills) / len(skills)
    diff = abs(user.skill_level - avg)
    return max(0.0, 1.0 - diff / 4.0)


def _distance_score(user: User, match: Match, max_distance_km):
    if not match.field or user.lat is None or user.lng is None:
        return 0.5, None
    venue = match.field.venue
    if not venue or venue.lat is None or venue.lng is None:
        return 0.5, None
    d = _haversine(user.lat, user.lng, venue.lat, venue.lng)
    cap = max_distance_km or 50.0
    return max(0.0, 1.0 - min(d / cap, 1.0)), d


def _schedule_score(match: Match, time_from) -> float:
    base = time_from or datetime.now(UTC)
    if base.tzinfo is None:
        base = base.replace(tzinfo=UTC)
    scheduled = match.scheduled_at
    if scheduled.tzinfo is None:
        scheduled = scheduled.replace(tzinfo=UTC)
    delta_h = abs((scheduled - base).total_seconds()) / 3600.0
    return max(0.0, 1.0 - min(delta_h / 168.0, 1.0))


def _haversine(lat1, lng1, lat2, lng2) -> float:
    lat1, lng1, lat2, lng2 = map(radians, [lat1, lng1, lat2, lng2])
    return 2 * 6371 * asin(sqrt(
        sin((lat2 - lat1) / 2) ** 2 +
        cos(lat1) * cos(lat2) * sin((lng2 - lng1) / 2) ** 2
    ))
