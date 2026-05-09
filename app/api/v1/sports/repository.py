from app.extensions import db
from app.models.sport import Sport


def list_sports():
    return db.session.query(Sport).order_by(Sport.name).all()


def get_sport(sport_id: int) -> Sport | None:
    return db.session.get(Sport, sport_id)


def create_sport(name: str, icon_url: str | None, default_team_size: int) -> Sport:
    s = Sport(name=name, icon_url=icon_url, default_team_size=default_team_size)
    db.session.add(s)
    db.session.commit()
    return s


def update_sport(sport_id: int, data: dict) -> Sport | None:
    s = get_sport(sport_id)
    if not s:
        return None
    for k, v in data.items():
        if v is not None:
            setattr(s, k, v)
    db.session.commit()
    return s


def delete_sport(sport_id: int) -> bool:
    s = get_sport(sport_id)
    if not s:
        return False
    db.session.delete(s)
    db.session.commit()
    return True
