"""Meaningful CRUD, data-integrity, security, and persistence checks."""

import sqlite3

import pytest

from app import create_app
from app.db import get_db


def read_students(app):
    with app.app_context():
        return [dict(row) for row in get_db().execute("SELECT * FROM students ORDER BY id")]


def test_empty_directory_is_accessible(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Your directory starts here" in response.data
    assert b"0 records" in response.data


def test_add_student_persists_record_and_redirects(app, post_form, student_data):
    response = post_form("/students/add", student_data)
    assert response.status_code == 303
    assert response.headers["Location"] == "/"
    records = read_students(app)
    assert len(records) == 1
    assert records[0]["name"] == "Mir Hamza"
    assert records[0]["email"] == "hamza@example.com"
    assert records[0]["semester"] == 7


def test_view_lists_multiple_students(client, post_form, student_data):
    post_form("/students/add", student_data)
    post_form("/students/add", {**student_data, "name": "Sara Ahmed", "email": "sara@example.com"})
    response = client.get("/")
    assert response.status_code == 200
    assert b"Mir Hamza" in response.data
    assert b"Sara Ahmed" in response.data
    assert b"2 records" in response.data


def test_update_changes_existing_student(app, client, post_form, student_data):
    post_form("/students/add", student_data)
    student_id = read_students(app)[0]["id"]
    assert client.get(f"/students/{student_id}/edit").status_code == 200
    changed = {"name": "Hamza Mir", "email": "mir@example.com", "course": "Computer Science", "semester": "8"}
    response = post_form(f"/students/{student_id}/edit", changed, follow_redirects=True)
    assert response.status_code == 200
    assert b"Student updated successfully." in response.data
    records = read_students(app)
    assert len(records) == 1
    assert records[0]["id"] == student_id
    assert records[0]["name"] == "Hamza Mir"
    assert records[0]["email"] == "mir@example.com"
    assert records[0]["course"] == "Computer Science"
    assert records[0]["semester"] == 8


def test_delete_confirmation_does_not_mutate_and_post_removes(app, client, post_form, student_data):
    post_form("/students/add", student_data)
    student_id = read_students(app)[0]["id"]
    confirmation = client.get(f"/students/{student_id}/delete")
    assert confirmation.status_code == 200
    assert b"Delete this student?" in confirmation.data
    assert len(read_students(app)) == 1
    response = post_form(f"/students/{student_id}/delete", follow_redirects=True)
    assert response.status_code == 200
    assert b"Student deleted successfully." in response.data
    assert read_students(app) == []


@pytest.mark.parametrize("field,value", [
    ("name", ""),
    ("name", "A" * 101),
    ("email", "invalid-email"),
    ("email", "a" * 250 + "@example.com"),
    ("course", " "),
    ("semester", "0"),
    ("semester", "9"),
    ("semester", "seven"),
    ("semester", "1.5"),
])
def test_invalid_input_is_rejected_without_insert(app, post_form, student_data, field, value):
    response = post_form("/students/add", {**student_data, field: value})
    assert response.status_code == 422
    assert b"Please correct the highlighted fields." in response.data
    assert read_students(app) == []


def test_duplicate_email_is_case_insensitive(app, post_form, student_data):
    post_form("/students/add", student_data)
    response = post_form("/students/add", {**student_data, "email": "HAMZA@EXAMPLE.COM"})
    assert response.status_code == 409
    assert b"A student with this email already exists." in response.data
    assert len(read_students(app)) == 1


def test_duplicate_email_update_preserves_previous_values(app, post_form, student_data):
    post_form("/students/add", student_data)
    post_form("/students/add", {**student_data, "name": "Sara Ahmed", "email": "sara@example.com"})
    student_id = read_students(app)[1]["id"]
    response = post_form(f"/students/{student_id}/edit", student_data)
    assert response.status_code == 409
    records = read_students(app)
    assert records[1]["name"] == "Sara Ahmed"
    assert records[1]["email"] == "sara@example.com"


def test_invalid_update_keeps_original_record(app, post_form, student_data):
    post_form("/students/add", student_data)
    original = read_students(app)[0]
    response = post_form(f"/students/{original['id']}/edit", {**student_data, "semester": "20"})
    assert response.status_code == 422
    assert read_students(app)[0] == original


@pytest.mark.parametrize("path", ["/students/999/edit", "/students/999/delete", "/missing"])
def test_missing_records_return_404(client, path):
    response = client.get(path)
    assert response.status_code == 404
    assert b"Student or page not found" in response.data


def test_missing_or_invalid_csrf_token_is_rejected(app, client, student_data):
    response = client.post("/students/add", data=student_data)
    assert response.status_code == 400
    client.get("/students/add")
    response = client.post("/students/add", data={**student_data, "csrf_token": "forged"})
    assert response.status_code == 400
    assert read_students(app) == []


def test_non_ascii_csrf_token_is_rejected_without_server_error(app, client, student_data):
    client.get("/students/add")
    response = client.post("/students/add", data={**student_data, "csrf_token": "invalid-\u2603"})
    assert response.status_code == 400
    assert read_students(app) == []


def test_name_is_escaped_and_sql_characters_remain_data(app, client, post_form, student_data):
    malicious_name = "<script>alert('x')</script>"
    response = post_form("/students/add", {**student_data, "name": malicious_name, "course": "CS'); DROP TABLE students;--"})
    assert response.status_code == 303
    page = client.get("/")
    assert b"<script>alert" not in page.data
    assert b"&lt;script&gt;" in page.data
    assert read_students(app)[0]["name"] == malicious_name
    assert len(read_students(app)) == 1


def test_whitespace_is_trimmed_and_email_normalized(app, post_form, student_data):
    post_form("/students/add", {**student_data, "name": "  Mir Hamza  ", "email": " HAMZA@EXAMPLE.COM ", "course": " Software Engineering "})
    record = read_students(app)[0]
    assert record["name"] == "Mir Hamza"
    assert record["email"] == "hamza@example.com"
    assert record["course"] == "Software Engineering"


def test_health_endpoint_checks_database_and_reports_version(app, client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json == {"status": "ok", "database": "ok", "version": app.config["APP_VERSION"]}


def test_health_returns_unavailable_when_schema_is_missing(app, client):
    with app.app_context():
        connection = get_db()
        connection.execute("DROP TABLE students")
        connection.commit()
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json["database"] == "unavailable"


def test_records_survive_recreating_application(app, post_form, student_data):
    post_form("/students/add", student_data)
    restarted = create_app({
        "TESTING": True,
        "SECRET_KEY": "different-test-secret",
        "DATABASE_PATH": app.config["DATABASE_PATH"],
    })
    response = restarted.test_client().get("/")
    assert response.status_code == 200
    assert b"Mir Hamza" in response.data
    assert len(read_students(restarted)) == 1


def test_database_constraint_rejects_out_of_range_semester(app):
    with app.app_context():
        connection = get_db()
        with pytest.raises(sqlite3.IntegrityError):
            with connection:
                connection.execute(
                    "INSERT INTO students (name, email, course, semester) VALUES (?, ?, ?, ?)",
                    ("Direct SQL", "direct@example.com", "Software Engineering", 9),
                )
    assert read_students(app) == []
