import os
from datetime import timedelta
from typing import ClassVar

from dotenv import load_dotenv

load_dotenv()


class _Base:
    APP_NAME = os.getenv("APP_NAME", "SportsHub")
    SECRET_KEY = os.getenv("SECRET_KEY", "")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        minutes=int(os.getenv("JWT_ACCESS_TOKEN_MINUTES", "15"))
    )
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(
        days=int(os.getenv("JWT_REFRESH_TOKEN_DAYS", "7"))
    )

    CORS_ORIGINS: ClassVar[list[str]] = [
        o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()
    ]

    RATE_LIMIT_LOGIN = os.getenv("RATE_LIMIT_LOGIN", "5/minute")
    RATE_LIMIT_REGISTER = os.getenv("RATE_LIMIT_REGISTER", "3/minute")
    RATE_LIMIT_DEFAULT = os.getenv("RATE_LIMIT_DEFAULT", "100/minute")

    MATCH_WEIGHT_SKILL = float(os.getenv("MATCH_WEIGHT_SKILL", "0.5"))
    MATCH_WEIGHT_DISTANCE = float(os.getenv("MATCH_WEIGHT_DISTANCE", "0.3"))
    MATCH_WEIGHT_SCHEDULE = float(os.getenv("MATCH_WEIGHT_SCHEDULE", "0.2"))

    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    SPEC_FORMAT = "json"
    DOCS_FAVICON = None
    AUTO_TAGS = True

    def __init__(self):
        self._validate()

    def _validate(self):
        if len(self.SECRET_KEY) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters")
        if len(self.JWT_SECRET_KEY) < 32:
            raise ValueError("JWT_SECRET_KEY must be at least 32 characters")
        if not self.SQLALCHEMY_DATABASE_URI:
            raise ValueError("DATABASE_URL is required")


class DevConfig(_Base):
    DEBUG = True
    TESTING = False


class TestConfig(_Base):
    DEBUG = False
    TESTING = True
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "TEST_DATABASE_URL", "sqlite:///:memory:"
    )
    RATELIMIT_ENABLED = False

    def _validate(self):
        pass


class ProdConfig(_Base):
    DEBUG = False
    TESTING = False


def get_config():
    env = os.getenv("FLASK_ENV", "development").lower()
    return {
        "development": DevConfig,
        "testing": TestConfig,
        "production": ProdConfig,
    }.get(env, DevConfig)
