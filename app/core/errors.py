import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

log = logging.getLogger(__name__)


class AppError(Exception):
    code = "APP_ERROR"
    status = 500

    def __init__(self, message: str, *, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class NotFoundError(AppError):
    code = "NOT_FOUND"
    status = 404


class ConflictError(AppError):
    code = "CONFLICT"
    status = 409


class ForbiddenError(AppError):
    code = "FORBIDDEN"
    status = 403


class UnauthorizedError(AppError):
    code = "UNAUTHORIZED"
    status = 401


class ValidationError(AppError):
    code = "VALIDATION_ERROR"
    status = 422


def _envelope(code: str, message: str, details: dict | None = None, status: int = 500):
    return jsonify({"error": {"code": code, "message": message, "details": details or {}}}), status


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def _app_error(e: AppError):
        return _envelope(e.code, e.message, e.details, e.status)

    @app.errorhandler(HTTPException)
    def _http(e: HTTPException):
        return _envelope(
            code=e.name.upper().replace(" ", "_"),
            message=e.description or e.name,
            status=e.code or 500,
        )

    @app.errorhandler(Exception)
    def _unhandled(e: Exception):
        log.exception("Unhandled exception")
        return _envelope("INTERNAL_ERROR", "An unexpected error occurred", status=500)
