#!/usr/bin/env python3
"""Run real browser CRUD checks against a running application.

Optional dependency: pip install -r requirements-browser.txt
Then: python -m playwright install chromium
Example: python scripts/browser_check.py --base-url http://localhost:5000

This script never starts Docker or claims a particular deployment type. Supply
--deployment-label to record whether the URL belongs to Compose or a native run.
It deletes its own temporary verification student. --seed-demo additionally
leaves three clearly fictional demo records in the target database.
"""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import uuid

from playwright.sync_api import expect, sync_playwright


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://localhost:5000")
    parser.add_argument("--output-dir", type=Path, default=Path("evidence/local/browser"))
    parser.add_argument("--chromium-path", help="Optional local Chromium executable")
    parser.add_argument("--deployment-label", default="User-supplied running application; deployment type not independently checked")
    parser.add_argument("--evidence-prefix", default="browser")
    parser.add_argument("--seed-demo", action="store_true", help="Leave three fictional demo records for screenshots")
    return parser.parse_args()


def main():
    args = parse_args()
    base_url = args.base_url.rstrip("/")
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    prefix = args.evidence_prefix
    if not prefix or any(character not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for character in prefix):
        raise ValueError("Use only letters, digits, hyphens, and underscores in --evidence-prefix")

    record = {
        "started_at_utc": datetime.now(timezone.utc).isoformat(),
        "base_url": base_url,
        "deployment_label": args.deployment_label,
        "deployment_type_independently_verified": False,
        "browser": "Chromium via Playwright",
        "screenshots_are_actual_browser_captures": True,
        "checks": [],
        "screenshots": [],
        "status": "running",
    }
    json_path = output_dir / "browser-verification.json"
    text_path = output_dir / "browser-verification.txt"
    temporary_email = f"browser-check-{uuid.uuid4().hex[:12]}@example.com"
    record["temporary_test_email"] = temporary_email

    def check(description):
        record["checks"].append({"description": description, "status": "passed"})

    def capture(page, name):
        filename = f"{prefix}-{name}.png"
        page.screenshot(path=str(output_dir / filename), full_page=True)
        record["screenshots"].append(filename)

    try:
        with sync_playwright() as playwright:
            launch_options = {"headless": True}
            if args.chromium_path:
                launch_options["executable_path"] = args.chromium_path
                launch_options["args"] = ["--no-sandbox", "--disable-dev-shm-usage"]
            browser = playwright.chromium.launch(**launch_options)
            record["browser_version"] = browser.version
            context = browser.new_context(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
            page = context.new_page()
            page.set_default_timeout(15000)

            response = page.goto(base_url + "/", wait_until="networkidle")
            assert response is not None and response.status == 200
            expect(page.get_by_role("heading", name="Student directory", exact=True)).to_be_visible()
            record["visible_version"] = page.locator(".version").inner_text()
            health = context.request.get(base_url + "/health")
            assert health.status == 200
            record["health_response"] = health.json()
            assert record["health_response"]["status"] == "ok"
            check("Directory loads in the browser and /health reports an available database")
            capture(page, "01-initial-directory")

            page.get_by_role("link", name="Add student", exact=True).click()
            page.get_by_label("Full name", exact=True).fill("Ayesha Khan")
            page.get_by_label("Email address", exact=True).fill(temporary_email)
            page.get_by_label("Course / degree", exact=True).fill("Software Engineering")
            page.get_by_label("Semester", exact=True).select_option("7")
            capture(page, "02-add-form")
            page.get_by_role("button", name="Add student", exact=True).click()
            expect(page.get_by_role("status")).to_have_text("Student added successfully.")
            row = page.locator("tbody tr").filter(has_text=temporary_email)
            expect(row).to_have_count(1)
            expect(row).to_contain_text("Ayesha Khan")
            expect(row).to_contain_text("Software Engineering")
            expect(row).to_contain_text("Semester 7")
            check("Add creates a student and the directory displays the saved fields")
            capture(page, "03-added-student")

            page.reload(wait_until="networkidle")
            expect(page.locator("tbody tr").filter(has_text=temporary_email)).to_have_count(1)
            check("View still displays the created student after a page reload")

            row = page.locator("tbody tr").filter(has_text=temporary_email)
            row.get_by_role("link", name="Edit Ayesha Khan", exact=True).click()
            expect(page.get_by_label("Full name", exact=True)).to_have_value("Ayesha Khan")
            page.get_by_label("Full name", exact=True).fill("Ayesha Khan Updated")
            page.get_by_label("Course / degree", exact=True).fill("Computer Science")
            page.get_by_label("Semester", exact=True).select_option("8")
            page.get_by_role("button", name="Save changes", exact=True).click()
            expect(page.get_by_role("status")).to_have_text("Student updated successfully.")
            row = page.locator("tbody tr").filter(has_text=temporary_email)
            expect(row).to_contain_text("Ayesha Khan Updated")
            expect(row).to_contain_text("Computer Science")
            expect(row).to_contain_text("Semester 8")
            check("Update saves the changed name, course, and semester")
            capture(page, "04-updated-student")

            row.get_by_role("link", name="Delete Ayesha Khan Updated", exact=True).click()
            expect(page.get_by_role("heading", name="Delete this student?", exact=True)).to_be_visible()
            expect(page.locator(".delete-record")).to_contain_text(temporary_email)
            capture(page, "05-delete-confirmation")
            page.get_by_role("button", name="Delete student", exact=True).click()
            expect(page.get_by_role("status")).to_have_text("Student deleted successfully.")
            expect(page.locator("tbody tr").filter(has_text=temporary_email)).to_have_count(0)
            page.reload(wait_until="networkidle")
            expect(page.locator("tbody tr").filter(has_text=temporary_email)).to_have_count(0)
            check("Delete requires confirmation and the student stays absent after reload")
            capture(page, "06-after-delete")

            if args.seed_demo:
                demos = [
                    ("Ayesha Khan", "demo.ayesha@example.com", "Software Engineering", "7"),
                    ("Bilal Ahmed", "demo.bilal@example.com", "Computer Science", "5"),
                    ("Sara Ali", "demo.sara@example.com", "Information Technology", "3"),
                ]
                for name, email, course, semester in demos:
                    page.goto(base_url + "/", wait_until="networkidle")
                    if page.locator("tbody tr").filter(has_text=email).count():
                        continue
                    page.get_by_role("link", name="Add student", exact=True).click()
                    page.get_by_label("Full name", exact=True).fill(name)
                    page.get_by_label("Email address", exact=True).fill(email)
                    page.get_by_label("Course / degree", exact=True).fill(course)
                    page.get_by_label("Semester", exact=True).select_option(semester)
                    page.get_by_role("button", name="Add student", exact=True).click()
                    expect(page.locator("tbody tr").filter(has_text=email)).to_have_count(1)
                record["persistent_fictional_demo_emails"] = [student[1] for student in demos]

            page.goto(base_url + "/", wait_until="networkidle")
            capture(page, "07-final-directory")
            page.set_viewport_size({"width": 390, "height": 844})
            expect(page.get_by_role("heading", name="Student directory", exact=True)).to_be_visible()
            expect(page.get_by_role("link", name="Add student", exact=True)).to_be_visible()
            capture(page, "08-mobile-directory")
            check("Directory heading and add action are visible at a 390-pixel mobile width")
            browser.close()
            record["status"] = "passed"
    except Exception as exc:
        record["status"] = "failed"
        record["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        record["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
        json_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        lines = [
            "ACTUAL BROWSER VERIFICATION",
            f"Result: {record['status']}",
            f"Deployment context: {args.deployment_label}",
            f"URL: {base_url}",
            f"Browser: {record.get('browser_version', 'launch failed')}",
            f"Visible version: {record.get('visible_version', 'not observed')}",
            "The script checks the application through Chromium; it does not verify Docker infrastructure.",
            "All screenshots are actual browser captures. Demo students are fictional.",
            "",
        ]
        lines.extend(f"PASS: {item['description']}" for item in record["checks"])
        if "error" in record:
            lines.extend(["", record["error"]])
        lines.extend(["", "Screenshots:", *record["screenshots"]])
        text_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"Browser verification: {record['status']}; {len(record['checks'])} checks passed")
        print(f"Evidence: {json_path}")
    return 0 if record["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
