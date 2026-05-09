import logging
import time
import uuid

from flask import g, request
from pythonjsonlogger import jsonlogger


def setup_logging(app):
    handler = logging.StreamHandler()
    fmt = jsonlogger.JsonFormatter(
        "%(asctime)s %(levelname)s %(name)s %(message)s"
    )
    handler.setFormatter(fmt)

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(app.config.get("LOG_LEVEL", "INFO"))

    @app.before_request
    def _start():
        g.request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex
        g.start_time = time.perf_counter()

    @app.after_request
    def _log(resp):
        duration_ms = (time.perf_counter() - g.start_time) * 1000
        logging.getLogger("request").info(
            "request",
            extra={
                "request_id": g.request_id,
                "method": request.method,
                "path": request.path,
                "status": resp.status_code,
                "duration_ms": round(duration_ms, 2),
            },
        )
        resp.headers["X-Request-ID"] = g.request_id
        return resp
