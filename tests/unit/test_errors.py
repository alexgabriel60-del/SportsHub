import pytest
from flask import Flask

from app.core.errors import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    ValidationError,
    register_error_handlers,
)


@pytest.fixture
def err_app():
    application = Flask(__name__)
    register_error_handlers(application)

    @application.route("/raise/<kind>")
    def raise_kind(kind):
        match kind:
            case "notfound":
                raise NotFoundError("widget not found")
            case "conflict":
                raise ConflictError("already exists", details={"field": "email"})
            case "forbidden":
                raise ForbiddenError("nope")
            case "validation":
                raise ValidationError("bad input", details={"x": ["required"]})
            case "boom":
                raise RuntimeError("kaboom")
        return ""

    return application


def test_envelope_for_app_error(err_app):
    client = err_app.test_client()
    r = client.get("/raise/notfound")
    assert r.status_code == 404
    body = r.get_json()
    assert body["error"]["code"] == "NOT_FOUND"
    assert body["error"]["message"] == "widget not found"


def test_envelope_for_validation(err_app):
    r = err_app.test_client().get("/raise/validation")
    assert r.status_code == 422
    assert r.get_json()["error"]["details"] == {"x": ["required"]}


def test_envelope_for_unhandled(err_app):
    r = err_app.test_client().get("/raise/boom")
    assert r.status_code == 500
    assert r.get_json()["error"]["code"] == "INTERNAL_ERROR"
