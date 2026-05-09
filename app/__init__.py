from apiflask import APIFlask

from app.config import get_config
from app.core.errors import register_error_handlers
from app.core.logging import setup_logging
from app.extensions import cors, db, jwt, limiter, migrate


def create_app(config_class=None):
    app = APIFlask(
        __name__,
        title="SportsHub API",
        version="1.0.0",
        docs_path="/docs",
        spec_path="/openapi.json",
    )

    cfg = config_class or get_config()
    app.config.from_object(cfg() if isinstance(cfg, type) else cfg)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    limiter.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    setup_logging(app)
    register_error_handlers(app)

    _register_blueprints(app)
    _register_jwt_callbacks(app)

    @app.cli.command("seed")
    def _seed_cmd():
        from app.seeds.seed import run
        run()
        print("Seed complete.")

    return app


def _register_blueprints(app):
    from app.auth.routes import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix="/api/v1/auth")

    from app.api.v1.users.routes import bp as users_bp
    app.register_blueprint(users_bp, url_prefix="/api/v1/users")

    from app.api.v1.sports.routes import bp as sports_bp
    app.register_blueprint(sports_bp, url_prefix="/api/v1/sports")

    from app.api.v1.roles.routes import bp as roles_bp
    app.register_blueprint(roles_bp, url_prefix="/api/v1/roles")

    from app.api.v1.venues_fields.routes import bp as venues_bp
    app.register_blueprint(venues_bp, url_prefix="/api/v1")

    from app.api.v1.teams.routes import bp as teams_bp
    app.register_blueprint(teams_bp, url_prefix="/api/v1/teams")

    from app.api.v1.bookings.routes import bp as bookings_bp
    app.register_blueprint(bookings_bp, url_prefix="/api/v1/bookings")

    from app.api.v1.matches.routes import bp as matches_bp
    app.register_blueprint(matches_bp, url_prefix="/api/v1/matches")

    from app.api.v1.reviews.routes import bp as reviews_bp
    app.register_blueprint(reviews_bp, url_prefix="/api/v1/reviews")

    from app.api.v1.favorites.routes import bp as favorites_bp
    app.register_blueprint(favorites_bp, url_prefix="/api/v1/favorites")

    from app.api.v1.notifications.routes import bp as notifications_bp
    app.register_blueprint(notifications_bp, url_prefix="/api/v1/notifications")

    from app.api.v1.achievements.routes import bp as achievements_bp
    app.register_blueprint(achievements_bp, url_prefix="/api/v1/achievements")

    from app.api.v1.reports.routes import bp as reports_bp
    app.register_blueprint(reports_bp, url_prefix="/api/v1/reports")

    from app.api.v1.availability.routes import bp as availability_bp
    app.register_blueprint(availability_bp, url_prefix="/api/v1")


def _register_jwt_callbacks(app):
    from app.auth.jwt_callbacks import register
    register(jwt)
