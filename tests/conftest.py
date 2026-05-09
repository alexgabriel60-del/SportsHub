import os

import pytest

os.environ.setdefault("FLASK_ENV", "testing")
os.environ.setdefault("SECRET_KEY", "test-secret-key-padding-padding-32")
os.environ.setdefault("JWT_SECRET_KEY", "test-jwt-secret-padding-padding-32")
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("TEST_DATABASE_URL", "sqlite:///:memory:")


@pytest.fixture(scope="session")
def app():
    from app import create_app
    from app.config import TestConfig
    application = create_app(TestConfig)
    with application.app_context():
        from app.extensions import db
        from app.models.sport import Sport
        db.create_all()
        if not db.session.query(Sport).filter_by(name="Football").first():
            db.session.add(Sport(name="Football", default_team_size=11))
            db.session.commit()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def db_session(app):
    from app.extensions import db
    yield db.session
    db.session.rollback()


@pytest.fixture(scope="session")
def seeded_field(app):
    from app.core.security import hash_password
    from app.extensions import db
    from app.models.field import Field
    from app.models.sport import Sport
    from app.models.user import User
    from app.models.venue import Venue

    with app.app_context():
        sport = db.session.query(Sport).filter_by(name="Football").first()
        if not sport:
            sport = Sport(name="Football", default_team_size=11)
            db.session.add(sport)
            db.session.flush()

        owner = db.session.query(User).filter_by(email="field_owner@x.io").first()
        if not owner:
            owner = User(
                email="field_owner@x.io",
                password_hash=hash_password("StrongPass1!"),
                full_name="Owner",
            )
            db.session.add(owner)
            db.session.flush()

        venue = db.session.query(Venue).filter_by(name="V1").first()
        if not venue:
            venue = Venue(name="V1", address="addr", owner_id=owner.id)
            db.session.add(venue)
            db.session.flush()

        field = db.session.query(Field).filter_by(name="F1", venue_id=venue.id).first()
        if not field:
            field = Field(
                venue_id=venue.id, sport_id=sport.id,
                name="F1", capacity=10, price_per_hour=20,
            )
            db.session.add(field)
            db.session.commit()

        yield field


@pytest.fixture()
def two_users(client):
    def _register(email):
        client.post("/api/v1/auth/register", json={
            "email": email, "password": "StrongPass1!", "full_name": email
        })
        tok = client.post("/api/v1/auth/login", json={
            "email": email, "password": "StrongPass1!"
        }).get_json()
        h = {"Authorization": f"Bearer {tok['access_token']}"}
        me = client.get("/api/v1/auth/me", headers=h).get_json()
        return h, me["id"]

    h_a, a_id = _register("two_a@x.io")
    h_b, b_id = _register("two_b@x.io")
    return h_a, a_id, h_b, b_id


@pytest.fixture()
def completed_match_for_two(app, two_users, seeded_field):
    from datetime import UTC, datetime, timedelta

    from app.extensions import db
    from app.models.match import Match
    from app.models.match_participant import MatchParticipant
    h_a, a_id, _h_b, b_id = two_users
    with app.app_context():
        m = Match(
            sport_id=seeded_field.sport_id,
            field_id=seeded_field.id,
            scheduled_at=datetime.now(UTC) - timedelta(hours=2),
            duration_minutes=60,
            status="completed",
            match_type="casual",
            max_players=10,
        )
        db.session.add(m)
        db.session.flush()
        db.session.add(MatchParticipant(match_id=m.id, user_id=a_id))
        db.session.add(MatchParticipant(match_id=m.id, user_id=b_id))
        db.session.commit()
        match_id = str(m.id)
    return h_a, b_id, match_id
