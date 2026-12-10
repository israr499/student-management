#!/usr/bin/env python3
"""Exercise real HTTP CRUD against a running deployment using only Python's standard library.

Creates a uniquely named temporary student and deletes only that student.
This supplements, but does not replace, the assignment's browser screenshots.
"""

import argparse
from html.parser import HTMLParser
from http.cookiejar import CookieJar
import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, Request, build_opener
from uuid import uuid4


class Page(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.token = None
        self.rows = {}
        self.current_id = None
        self.feed(content)

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "input" and attributes.get("name") == "csrf_token":
            self.token = attributes.get("value")
        if tag == "tr" and "data-student-id" in attributes:
            self.current_id = attributes["data-student-id"]
            self.rows[self.current_id] = []

    def handle_data(self, data):
        if self.current_id is not None:
            self.rows[self.current_id].append(data)

    def handle_endtag(self, tag):
        if tag == "tr":
            self.current_id = None

    def student_id(self, email):
        matches = [key for key, parts in self.rows.items() if email in " ".join(parts)]
        if len(matches) != 1:
            raise RuntimeError(f"Expected one row for the temporary student, found {len(matches)}.")
        return matches[0]


def verify(base_url, expected_version=None):
    base_url = base_url.rstrip("/")
    client = build_opener(HTTPCookieProcessor(CookieJar()))
    student_id = None

    def get(path):
        with client.open(base_url + path, timeout=15) as response:
            return response.read().decode("utf-8")

    def post(path, fields):
        token = Page(get(path)).token
        if not token:
            raise RuntimeError(f"No CSRF token found in {path}.")
        payload = urlencode({**fields, "csrf_token": token}).encode("utf-8")
        request = Request(base_url + path, data=payload, method="POST")
        with client.open(request, timeout=15) as response:
            return response.read().decode("utf-8")

    health = json.loads(get("/health"))
    if health.get("status") != "ok" or health.get("database") != "ok":
        raise RuntimeError(f"Unhealthy response: {health!r}")
    if expected_version and health.get("version") != expected_version:
        raise RuntimeError(f"Expected version {expected_version}; server reports {health.get('version')}.")
    print(f"PASS health: application {health['version']}; SQLite available")

    email = f"devops-check-{uuid4().hex[:12]}@example.com"
    fields = {"name": "Deployment Check", "email": email, "course": "Software Engineering", "semester": "7"}
    try:
        content = post("/students/add", fields)
        student_id = Page(content).student_id(email)
        print("PASS add: temporary student created")
        Page(get("/")).student_id(email)
        print("PASS view: student appears in directory")
        fields.update(name="Deployment Check Updated", course="DevOps Engineering", semester="8")
        content = post(f"/students/{student_id}/edit", fields)
        row = " ".join(Page(content).rows[student_id])
        if "Deployment Check Updated" not in row or "DevOps Engineering" not in row or "Semester 8" not in row:
            raise RuntimeError("Updated values were not found in the student's row.")
        print("PASS update: name, course and semester changed")
        content = post(f"/students/{student_id}/delete", {})
        if email in content:
            raise RuntimeError("The student still appears after deletion.")
        student_id = None
        print("PASS delete: temporary student removed")
        print("All live HTTP checks passed.")
    finally:
        if student_id is not None:
            try:
                post(f"/students/{student_id}/delete", {})
                print("Cleanup: removed the temporary test record.")
            except (HTTPError, URLError, RuntimeError):
                print(f"Cleanup incomplete: remove the test student with email {email} manually.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://localhost:5000")
    parser.add_argument("--expected-version")
    args = parser.parse_args()
    try:
        verify(args.base_url, args.expected_version)
    except (HTTPError, URLError, RuntimeError, ValueError, KeyError) as error:
        raise SystemExit(f"FAIL: {error}") from error


if __name__ == "__main__":
    main()

