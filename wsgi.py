"""Gunicorn entry point: gunicorn --bind 0.0.0.0:5000 wsgi:app."""

import os

from app import create_app

if not os.environ.get("SECRET_KEY"):
    raise RuntimeError("Set SECRET_KEY before running Gunicorn; the Ansible-generated .env is used by Compose.")

app = create_app()
