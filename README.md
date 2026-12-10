# Student Management System - DevOps Assignment 2

**Bahria University, Karachi Campus | SEN-429 | BSE-7 | Fall 2026**

A working Flask and SQLite application with student create, read, update and delete operations, pytest, GitHub Actions, Docker Compose, Terraform and Ansible.

## Architecture

Developers commit to a feature branch and merge into `development`, then `main`. GitHub Actions checks out the source, selects Python 3.12, installs dependencies, runs automated tests and builds a Docker image. Terraform creates the Docker bridge network and persistent SQLite volume. Ansible installs local Python dependencies and writes the private `.env` configuration. Docker Compose builds and starts the Flask application through Gunicorn. The browser reaches the application at `http://localhost:5000`.

SQLite is an embedded database in the application process. It does not need a separate database server container. Its database file lives at `/data/students.db` in the Terraform-managed volume. Compose declares that volume and network as external resources and reuses them.

## Project layout

| Path | Responsibility |
| --- | --- |
| `app/` | Flask factory, routes, SQLite schema, HTML templates and local static assets |
| `tests/` | Isolated pytest tests using Flask's test client |
| `.github/workflows/ci.yml` | Automated tests, Docker build and container health smoke check |
| `Dockerfile`, `docker-compose.yml` | Application image and local deployment |
| `terraform/` | Docker network, volume, variables and outputs |
| `ansible/` | Local configuration, dependency installation and environment template |
| `scripts/` | Live verification and version-update helpers |
| `docs/` | Setup guide, report and submission evidence checklist |
| `evidence/environment/` | Results actually collected in the supplied execution environment |

## Start here

**Current release: 1.1.0.** Use [the complete setup and demonstration guide](docs/SETUP_AND_DEMO.md), including Windows/WSL2 setup, tool installation, Git-bundle restoration, all seven tasks, commands, expected outputs, update instructions and cleanup.

Commands below run from project root in Ubuntu 24.04 or WSL2 Ubuntu 24.04. Start Docker Desktop/Engine first and verify `docker info`. Install Terraform and Git as explained in the guide. The ZIP's Git bundle preserves the actual `main`, `development` and `feature/student-crud` history; restore it before pushing to GitHub.

```bash
python3 -m venv .ansible-venv
.ansible-venv/bin/python -m pip install -r requirements-ansible.txt
mkdir -p evidence/local

terraform -chdir=terraform init
terraform -chdir=terraform validate
terraform -chdir=terraform plan -out=deployment.tfplan
terraform -chdir=terraform apply deployment.tfplan
terraform -chdir=terraform output
terraform -chdir=terraform output -json ansible_vars \
  > ansible/terraform-vars.json

.ansible-venv/bin/ansible-playbook -i ansible/inventory.ini \
  ansible/playbook.yml -e @ansible/terraform-vars.json
.ansible-venv/bin/ansible-playbook -i ansible/inventory.ini \
  ansible/playbook.yml -e @ansible/terraform-vars.json

.venv/bin/python -m pytest -v
docker compose config --quiet
docker compose build web
docker compose up -d --wait --wait-timeout 120
docker compose ps
.venv/bin/python scripts/verify_deployment.py --expected-version 1.1.0
```

Open **http://localhost:5000**. Add a student, view the directory, edit the student and confirm deletion of a disposable record. If you change `host_port` in Terraform, use that port in the browser and in the live-check script's `--base-url` argument.

## What has actually been verified

| Check | Result in the supplied workspace |
| --- | --- |
| Application tests | **28 passed** using pytest and Flask's test client |
| Live HTTP CRUD | Passed against native Gunicorn for releases 1.0.0 and 1.1.0 |
| Native update persistence | A pre-update student survived process replacement and version change |
| Ansible | First run `changed=4`; unchanged second run `changed=0`; both `failed=0` |
| Compose configuration | Real `docker compose config --quiet` passed |
| Terraform | `fmt` and `init` passed; `validate` was blocked by a prohibited provider RPC socket |
| Git history | Actual local branches, commits and feature merge, preserved in the bundle |
| Browser | Blocked by the environment's Unix-socket restriction; no screenshots fabricated |
| Docker execution / Terraform lifecycle / GitHub Actions | Require the student's local Docker machine or GitHub account; not claimed successful here |

Read [the execution record](evidence/VERIFICATION.md) for evidence and limitations. Complete the pending machine/account executions before submitting; source implementation and expected outputs do not replace their required execution evidence.

## Documentation

- [Professional report, editable Markdown source](docs/REPORT.md); Word and PDF copies are in `docs/`.
- [Full setup, commands and demonstration guide](docs/SETUP_AND_DEMO.md).
- [Requirements mapped to implementation and evidence](docs/REQUIREMENTS_MATRIX.md).
- [Submission screenshot and source checklist](docs/SUBMISSION_CHECKLIST.md).
- [Architecture source](docs/architecture.mmd).

## Useful commands

```bash
# Tests; each fixture uses its own temporary database
.venv/bin/python -m pytest -v

# Inspect without dumping the signing secret
docker compose ps
docker compose logs --tail=50 web
docker inspect "$(docker compose ps -q web)" \
  --format '{{.State.Status}} {{.State.Health.Status}}'

# Visible source update; keep existing students for persistence evidence
.venv/bin/python scripts/set_version.py 1.2.0
.venv/bin/python -m pytest -v
docker compose build web
docker compose up -d --force-recreate --wait --wait-timeout 120
.venv/bin/python scripts/verify_deployment.py --expected-version 1.2.0

# Stop/remove the application while retaining the external volume/network
docker compose down

# Final assignment cleanup, after saving evidence and any desired backup
terraform -chdir=terraform destroy
```

**Terraform destroy deletes the managed database volume and its records.** Complete upgrade and persistence evidence before cleanup. The deployment guide includes the Git commands to commit/merge the update and a SQLite backup command.

## Application behavior

The student fields are name, unique email, course/degree and semester 1-8. Forms validate input on the server, preserve previous data on failed updates, and use session-bound CSRF protection. SQL queries use parameters. GET deletion displays confirmation; POST performs deletion. `/health` queries the database and returns `status`, `database` and `version`.

Gunicorn requires `SECRET_KEY`. Ansible generates and persists it locally; Compose injects it. Local native development must explicitly export `.env` as shown in the guide. Do not commit `.env`, `.secrets`, active databases, Terraform state or Python environments.

This is a local classroom deployment. The workflow automates CI and a disposable container smoke test on GitHub. The student executes the Compose deployment on their own computer; no remote continuous-deployment service or paid cloud account is required.

