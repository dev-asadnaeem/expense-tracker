import os
from dotenv import load_dotenv
from flask import Flask, render_template
from flask_wtf.csrf import CSRFError, CSRFProtect

from app.mfa import check_mfa_key

load_dotenv()

csrf = CSRFProtect()


def create_app(test_config=None):
    """Create and configure the Flask application."""
    app = Flask(__name__)

    is_production = os.getenv("FLASK_ENV", "development") == "production"
    secret_key = os.getenv("SECRET_KEY")

    if is_production and not secret_key:
        raise RuntimeError("SECRET_KEY environment variable must be set in production.")
    if is_production:
        # Every login needs MFA, so a missing or malformed key must stop startup.
        check_mfa_key()

    app.config.from_mapping(
        SECRET_KEY=secret_key or "dev-only-fallback-key-change-in-prod",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=is_production,
        MYSQL_HOST=os.getenv("MYSQL_HOST", "localhost"),
        MYSQL_PORT=int(os.getenv("MYSQL_PORT", "3306")),
        MYSQL_USER=os.getenv("MYSQL_USER", "root"),
        MYSQL_PASSWORD=os.getenv("MYSQL_PASSWORD", ""),
        MYSQL_DATABASE=os.getenv("MYSQL_DATABASE", "expense_tracker"),
        MYSQL_SSL_CA=os.getenv("MYSQL_SSL_CA"),
    )

    if test_config is not None:
        app.config.update(test_config)

    if is_production:
        app.debug = False  # never show debug output, even if FLASK_DEBUG=1 is set

    csrf.init_app(app)

    from app.db import close_db
    app.teardown_appcontext(close_db)

    from app.routes import main_bp
    app.register_blueprint(main_bp)

    from app.auth import auth_bp
    app.register_blueprint(auth_bp)

    from app.expenses import expenses_bp
    app.register_blueprint(expenses_bp)

    from app.api import api_bp
    csrf.exempt(api_bp)
    app.register_blueprint(api_bp)

    @app.errorhandler(404)
    def not_found_error(error):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def internal_error(error):
        return render_template("500.html"), 500

    @app.errorhandler(CSRFError)
    def handle_csrf_error(error):
        return render_template("404.html"), 400

    return app
