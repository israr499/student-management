"""Student CRUD routes with server-side validation and parameterized SQL."""

import re
import sqlite3

from flask import Blueprint, abort, current_app, flash, jsonify, redirect, render_template, request, url_for

from .db import get_db

students = Blueprint("students", __name__)
EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def get_student_or_404(student_id):
    student = get_db().execute(
        "SELECT * FROM students WHERE id = ?", (student_id,)
    ).fetchone()
    if student is None:
        abort(404)
    return student


def validate_student(form):
    data = {
        "name": form.get("name", "").strip(),
        "email": form.get("email", "").strip().lower(),
        "course": form.get("course", "").strip(),
        "semester": form.get("semester", "").strip(),
    }
    errors = {}
    if not 2 <= len(data["name"]) <= 100:
        errors["name"] = "Enter a name between 2 and 100 characters."
    if len(data["email"]) > 254 or not EMAIL_PATTERN.fullmatch(data["email"]):
        errors["email"] = "Enter a valid email address, such as student@example.com."
    if not 2 <= len(data["course"]) <= 100:
        errors["course"] = "Enter a course between 2 and 100 characters."
    try:
        semester = int(data["semester"])
        if not 1 <= semester <= 8:
            raise ValueError
        data["semester"] = semester
    except (ValueError, TypeError):
        errors["semester"] = "Select a semester from 1 to 8."
    return data, errors


@students.get("/")
def index():
    records = get_db().execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    return render_template("index.html", students=records)


@students.route("/students/add", methods=["GET", "POST"])
def add():
    data = {"name": "", "email": "", "course": "", "semester": ""}
    errors = {}
    status = 200
    if request.method == "POST":
        data, errors = validate_student(request.form)
        if errors:
            status = 422
        else:
            connection = get_db()
            try:
                with connection:
                    connection.execute(
                        "INSERT INTO students (name, email, course, semester) VALUES (?, ?, ?, ?)",
                        (data["name"], data["email"], data["course"], data["semester"]),
                    )
            except sqlite3.IntegrityError:
                errors["email"] = "A student with this email already exists."
                status = 409
            else:
                flash("Student added successfully.", "success")
                return redirect(url_for("students.index"), code=303)
    return render_template("student_form.html", student=data, errors=errors, editing=False), status


@students.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
def edit(student_id):
    data = dict(get_student_or_404(student_id))
    errors = {}
    status = 200
    if request.method == "POST":
        data, errors = validate_student(request.form)
        if errors:
            status = 422
        else:
            connection = get_db()
            try:
                with connection:
                    connection.execute(
                        "UPDATE students SET name = ?, email = ?, course = ?, semester = ? WHERE id = ?",
                        (data["name"], data["email"], data["course"], data["semester"], student_id),
                    )
            except sqlite3.IntegrityError:
                errors["email"] = "A student with this email already exists."
                status = 409
            else:
                flash("Student updated successfully.", "success")
                return redirect(url_for("students.index"), code=303)
    return render_template("student_form.html", student=data, errors=errors, editing=True), status


@students.route("/students/<int:student_id>/delete", methods=["GET", "POST"])
def delete(student_id):
    student = get_student_or_404(student_id)
    if request.method == "POST":
        connection = get_db()
        with connection:
            connection.execute("DELETE FROM students WHERE id = ?", (student_id,))
        flash("Student deleted successfully.", "success")
        return redirect(url_for("students.index"), code=303)
    return render_template("delete.html", student=student)


@students.get("/health")
def health():
    try:
        get_db().execute("SELECT id FROM students LIMIT 1").fetchone()
    except sqlite3.Error:
        return jsonify(status="error", database="unavailable", version=current_app.config["APP_VERSION"]), 503
    return jsonify(status="ok", database="ok", version=current_app.config["APP_VERSION"])


@students.app_errorhandler(400)
def bad_request(error):
    return render_template("error.html", code=400, title="Please reload the form", message=error.description), 400


@students.app_errorhandler(404)
def not_found(_error):
    return render_template("error.html", code=404, title="Student or page not found", message="The requested record may have been deleted. Return to the directory to continue."), 404
