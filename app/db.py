"""Small SQLite helpers; a connection belongs to one Flask request."""

import sqlite3
from pathlib import Path

from flask import current_app, g


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE_PATH"], timeout=10)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db():
    """CREATE IF NOT EXISTS preserves existing records on every restart."""
    connection = get_db()
    connection.executescript(Path(__file__).with_name("schema.sql").read_text())
    connection.commit()


def init_app(app):
    app.teardown_appcontext(close_db)
