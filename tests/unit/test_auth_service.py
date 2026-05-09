import pytest

from app.auth import service
from app.core.errors import ConflictError, UnauthorizedError


def test_register_creates_user(app):
    with app.app_context():
        out = service.register(
            email="new_unit@x.io", password="StrongPass1!", full_name="New", phone=None
        )
        assert out.email == "new_unit@x.io"


def test_register_rejects_duplicate(app):
    with app.app_context():
        service.register(email="dup_unit@x.io", password="StrongPass1!", full_name="A", phone=None)
        with pytest.raises(ConflictError):
            service.register(email="dup_unit@x.io", password="StrongPass1!", full_name="A", phone=None)


def test_login_wrong_password_raises(app):
    with app.app_context():
        service.register(email="lp_unit@x.io", password="StrongPass1!", full_name="L", phone=None)
        with pytest.raises(UnauthorizedError):
            service.authenticate(email="lp_unit@x.io", password="WRONG")
