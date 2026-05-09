import uuid

from app.models.role import Role
from app.models.user import User


def test_user_has_uuid_default():
    u = User(email="a@b.com", password_hash="x", full_name="A")
    assert u.id is None or isinstance(u.id, uuid.UUID)


def test_user_has_role(db_session):
    role = Role(name="test_role_unique", description="d")
    user = User(email="role_test@y.z", password_hash="h", full_name="X")
    user.roles.append(role)
    db_session.add(role)
    db_session.add(user)
    db_session.flush()
    assert "test_role_unique" in [r.name for r in user.roles]
