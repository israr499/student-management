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

The detailed execution guide and verified-results record are supplied with the completed project. Commands are run from this directory in an Ubuntu 24.04 or WSL2 Ubuntu 24.04 terminal unless a step explicitly says otherwise.

