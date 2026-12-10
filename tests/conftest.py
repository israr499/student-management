"""Each test receives an isolated SQLite file and signed-cookie client."""

import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    return create_app({
        "TESTING": True,
        "SECRET_KEY": "test-only-secret",
        "DATABASE_PATH": str(tmp_path / "test-students.db"),
    })


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def student_data():
    return {
        "name": "Mir Hamza",
        "email": "hamza@example.com",
        "course": "Software Engineering",
        "semester": "7",
    }


@pytest.fixture
def post_form(client):
    """Use an authentic session token instead of disabling CSRF in tests."""
    client.get("/students/add")
    with client.session_transaction() as session:
        token = session["csrf_token"]

    def submit(url, data=None, follow_redirects=False):
        return client.post(url, data={**(data or {}), "csrf_token": token}, follow_redirects=follow_redirects)

    return submit
