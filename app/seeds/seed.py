from datetime import UTC, datetime, timedelta

from app.core.security import hash_password
from app.extensions import db
from app.models.field import Field
from app.models.field_slot import FieldSlot
from app.models.match import Match
from app.models.match_participant import MatchParticipant
from app.models.review import Review
from app.models.role import Role
from app.models.sport import Sport
from app.models.team import Team
from app.models.team_member import TeamMember
from app.models.user import User
from app.models.venue import Venue

ROLES = [
    ("user", "Standard user"),
    ("team_captain", "Captains a team"),
    ("venue_owner", "Owns a venue"),
    ("admin", "Administrator"),
]

SPORTS = [
    ("Football", 11),
    ("Basketball", 5),
    ("Tennis", 2),
    ("Volleyball", 6),
    ("Padel", 4),
]

DEMO_USERS = [
    ("player1@sportshub.local", "Player One", 2.5, 47.0458, 21.9189),
    ("player2@sportshub.local", "Player Two", 3.0, 47.0510, 21.9250),
    ("player3@sportshub.local", "Player Three", 4.0, 47.0400, 21.9100),
    ("player4@sportshub.local", "Player Four", 1.5, 47.0600, 21.9300),
    ("player5@sportshub.local", "Player Five", 3.5, 47.0350, 21.9050),
    ("captain1@sportshub.local", "Captain One", 4.0, 47.0458, 21.9189),
    ("captain2@sportshub.local", "Captain Two", 3.5, 47.0500, 21.9200),
    ("owner1@sportshub.local", "Venue Owner One", 2.0, 47.0420, 21.9150),
    ("owner2@sportshub.local", "Venue Owner Two", 2.0, 47.0480, 21.9220),
    ("reporter@sportshub.local", "Reporter User", 1.0, 47.0460, 21.9190),
]


def run():
    _seed_roles()
    _seed_sports()
    _seed_admin()
    _seed_demo_users()
    _seed_venues_and_fields()
    _seed_teams()
    _seed_matches()
    db.session.commit()
    print("Seed complete.")


def _seed_roles():
    for name, desc in ROLES:
        if not db.session.query(Role).filter_by(name=name).first():
            db.session.add(Role(name=name, description=desc))
    db.session.flush()


def _seed_sports():
    for name, size in SPORTS:
        if not db.session.query(Sport).filter_by(name=name).first():
            db.session.add(Sport(name=name, default_team_size=size))
    db.session.flush()


def _get_role(name):
    return db.session.query(Role).filter_by(name=name).first()


def _seed_admin():
    if db.session.query(User).filter_by(email="admin@sportshub.local").first():
        return
    admin = User(
        email="admin@sportshub.local",
        password_hash=hash_password("Admin1234!"),
        full_name="Admin",
        is_active=True,
        skill_level=3.0,
    )
    db.session.add(admin)
    db.session.flush()
    admin_role = _get_role("admin")
    user_role = _get_role("user")
    if admin_role:
        admin.roles.append(admin_role)
    if user_role:
        admin.roles.append(user_role)


def _seed_demo_users():
    user_role = _get_role("user")
    for email, name, skill, lat, lng in DEMO_USERS:
        if db.session.query(User).filter_by(email=email).first():
            continue
        u = User(
            email=email,
            password_hash=hash_password("Demo1234!"),
            full_name=name,
            skill_level=skill,
            lat=lat,
            lng=lng,
            is_active=True,
        )
        db.session.add(u)
        db.session.flush()
        if user_role:
            u.roles.append(user_role)
    db.session.flush()


def _seed_venues_and_fields():
    owner = db.session.query(User).filter_by(email="owner1@sportshub.local").first()
    if not owner:
        return
    football = db.session.query(Sport).filter_by(name="Football").first()
    basketball = db.session.query(Sport).filter_by(name="Basketball").first()

    venues_data = [
        ("Arena Nord", "Str. Republicii 1, Oradea", 47.0458, 21.9189),
        ("SportPlex Central", "Calea Aradului 14, Oradea", 47.0510, 21.9250),
        ("Green Fields", "Str. Independentei 22, Oradea", 47.0400, 21.9100),
    ]
    for v_name, v_addr, v_lat, v_lng in venues_data:
        if db.session.query(Venue).filter_by(name=v_name).first():
            continue
        venue = Venue(name=v_name, address=v_addr, lat=v_lat, lng=v_lng, owner_id=owner.id)
        db.session.add(venue)
        db.session.flush()

        if football:
            f = Field(venue_id=venue.id, sport_id=football.id, name="Teren Fotbal 1",
                      capacity=22, price_per_hour=50)
            db.session.add(f)
            db.session.flush()
            for day in range(7):
                db.session.add(FieldSlot(field_id=f.id, day_of_week=day,
                                         start_time=datetime.strptime("08:00", "%H:%M").time(),
                                         end_time=datetime.strptime("22:00", "%H:%M").time()))

        if basketball:
            f2 = Field(venue_id=venue.id, sport_id=basketball.id, name="Teren Baschet 1",
                       capacity=10, price_per_hour=30)
            db.session.add(f2)
    db.session.flush()


def _seed_teams():
    cap1 = db.session.query(User).filter_by(email="captain1@sportshub.local").first()
    cap2 = db.session.query(User).filter_by(email="captain2@sportshub.local").first()
    football = db.session.query(Sport).filter_by(name="Football").first()
    if not cap1 or not football:
        return

    for team_name, captain in [("Oradea Lions", cap1), ("Bihor Eagles", cap2)]:
        if db.session.query(Team).filter_by(name=team_name).first():
            continue
        t = Team(name=team_name, sport_id=football.id, captain_id=captain.id, skill_level=3.0)
        db.session.add(t)
        db.session.flush()
        db.session.add(TeamMember(team_id=t.id, user_id=captain.id, role_in_team="captain"))

        captain_role = _get_role("team_captain")
        if captain_role and captain_role not in captain.roles:
            captain.roles.append(captain_role)

        players = db.session.query(User).filter(
            User.email.in_(["player1@sportshub.local", "player2@sportshub.local"])
        ).all()
        for p in players:
            db.session.add(TeamMember(team_id=t.id, user_id=p.id))
    db.session.flush()


def _seed_matches():
    football = db.session.query(Sport).filter_by(name="Football").first()
    first_field = db.session.query(Field).first()
    cap1 = db.session.query(User).filter_by(email="captain1@sportshub.local").first()
    p1 = db.session.query(User).filter_by(email="player1@sportshub.local").first()
    p2 = db.session.query(User).filter_by(email="player2@sportshub.local").first()
    if not football or not cap1:
        return

    now = datetime.now(UTC)
    matches_data = [
        ("scheduled", now + timedelta(days=3)),
        ("scheduled", now + timedelta(days=7)),
        ("completed", now - timedelta(hours=48)),
    ]

    for status, sched_at in matches_data:
        m = Match(
            sport_id=football.id,
            field_id=first_field.id if first_field else None,
            scheduled_at=sched_at,
            duration_minutes=90,
            status=status,
            match_type="casual",
            max_players=22,
            created_by_id=cap1.id,
        )
        db.session.add(m)
        db.session.flush()
        db.session.add(MatchParticipant(match_id=m.id, user_id=cap1.id, attended=(status == "completed")))
        if p1:
            db.session.add(MatchParticipant(match_id=m.id, user_id=p1.id, attended=(status == "completed")))

        if status == "completed" and p1 and p2:
            db.session.add(MatchParticipant(match_id=m.id, user_id=p2.id, attended=True))
            db.session.flush()
            rev = Review(reviewer_id=cap1.id, target_user_id=p1.id, match_id=m.id,
                         rating=4, comment="Good game!")
            db.session.add(rev)
    db.session.flush()
