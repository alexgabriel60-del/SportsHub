import types

import pytest

from app.config import DevConfig, TestConfig, _Base, get_config


def test_dev_config_is_debug():
    assert DevConfig.DEBUG is True
    assert DevConfig.TESTING is False


def test_prod_config_rejects_weak_secret():
    # _validate() is testable directly — class attrs are frozen at import time
    fake = types.SimpleNamespace(
        SECRET_KEY="short",
        JWT_SECRET_KEY="short",
        SQLALCHEMY_DATABASE_URI="postgresql+psycopg://x:y@h/db",
    )
    with pytest.raises(ValueError, match="SECRET_KEY"):
        _Base._validate(fake)


def test_get_config_picks_by_env(monkeypatch):
    monkeypatch.setenv("FLASK_ENV", "testing")
    assert get_config() is TestConfig
