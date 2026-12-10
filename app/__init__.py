"""Flask application factory for the Student Management System."""

import os
from pathlib import Path

from flask import Flask

from . import db
from .security import init_csrf
from .version import APP_VERSION


def create_app(test_config=None):
    """Create one independent application, including its SQLite schema."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "local-development-change-this-key"),
        DATABASE_PATH=os.environ.get(
            "DATABASE_PATH", str(Path(app.instance_path) / "students.db")
        ),
        APP_VERSION=APP_VERSION,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=16 * 1024,
    )
    if test_config is not None:
        app.config.update(test_config)

    Path(app.config["DATABASE_PATH"]).parent.mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    init_csrf(app)

    from .routes import students

    app.register_blueprint(students)
    with app.app_context():
        db.init_db()
    return app
