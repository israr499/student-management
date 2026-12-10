# Requirements traceability matrix

Primary source: the supplied **DevOps Assignment 2, SEN-429, Fall 2026**, Bahria University Karachi Campus, pages 1-4. Class BSE-7; instructor Engr. Muhammad Faisal; total 10 marks; deadline **13 December 2026**.

`Implemented` describes editable source. `Verified` means an actual command or check ran successfully. Neither term implies that the student has already published the repository or deployed a Docker container. See [`evidence/VERIFICATION.md`](../evidence/VERIFICATION.md) for the final execution record and [`SUBMISSION_CHECKLIST.md`](SUBMISSION_CHECKLIST.md) for screenshot filenames.

## Assignment requirements

| Task and PDF page | Mandatory requirement | Implementation files / mechanism | Actual evidence and remaining work |
| --- | --- | --- | --- |
| Application, p. 2 | Add, view, update and delete students | `app/routes.py`, `app/db.py`, `app/schema.sql`, `app/templates/`; validated HTML forms backed by SQLite | CRUD is covered by passing pytest cases. Final local browser results are recorded separately. Student must demonstrate all four functions after Compose deployment (`E12a`-`E12d`). |
| 1: Source management, p. 2 | Git/GitHub repository; uploaded source; `main` and `development`; at least three meaningful commits; feature branch merged into development | Actual local branches `main`, `development`, `feature/student-crud`; four substantive commits; feature-to-development and development-to-main merges; supplied Git history bundle | Local graph verified. GitHub repository URL, uploaded branches and screenshots remain student-account steps (`E01`, `E02`). |
| 2: Build and CI, p. 2 | GitHub Actions checkout, application build and automatic tests | `.github/workflows/ci.yml`: checkout; Python 3.12; dependency install; syntax check; pytest; Docker build; container health smoke test; test artifact | Workflow source implemented. Hosted workflow has not run in the supplied environment; obtain a successful run against the submitted commit (`E03`). |
| 3: Testing and quality, p. 2 | At least three tests, executed automatically | `tests/conftest.py`, `tests/test_students.py`, `pytest.ini`, `requirements-dev.txt`; isolated Flask test clients and temporary SQLite files | **28 passed** in actual local execution. Tests cover CRUD, invalid/duplicate input, CSRF, escaping, health, database constraints and persistence. Log/XML are in `evidence/environment/`. Capture local/CI test output (`E04`). |
| 4: Docker, pp. 2-3 | Dockerfile; image build; container execution; port mapping; Compose; database service if applicable | `Dockerfile`, `docker-compose.yml`, `.dockerignore`; Gunicorn runs as UID 10001; localhost port 5000 maps to container port 5000; external named volume mounts `/data` | Compose configuration validation passed with Compose 2.39.2. Image build and container runtime were not executed because no daemon was available. Capture build, healthy container, port and mounts (`E05`, `E06`, `E14`). |
| 5: Terraform, p. 3 | Install Terraform; at least two meaningful resources; input variables; outputs; init, validate, plan, apply, output, destroy; local provider | `terraform/main.tf`, `variables.tf`, `outputs.tf`, `terraform.tfvars`, `.terraform.lock.hcl`; provider `kreuzwerker/docker` 3.6.2; bridge network plus persistent SQLite volume | Terraform 1.9.8 formatting/init passed and provider lock generated. Validate was attempted but blocked by the environment's provider communication socket restriction. Plan/apply/output/destroy were not executed. Complete all commands on a Docker-capable host (`E07a`-`E09`, `E15`). |
| 6: Ansible, p. 3 | Inventory; playbook; at least two configuration tasks; successful execution; idempotency | `ansible/inventory.ini`, `ansible/playbook.yml`, `ansible/group_vars/all.yml`, `ansible/templates/app.env.j2`, `ansible.cfg`; create virtual environment, install dependencies, preserve secret, render Compose environment | Actual Ansible 2.18.6 first run: **ok=7, changed=4, failed=0**. Actual unchanged second run: **ok=7, changed=0, failed=0**. Both logs supplied. Repeat/capture on the student machine (`E10`, `E11`). |
| 7: Deployment, pp. 3-4 | Compose deployment; browser access; all CRUD; code update and updated deployment | Compose deployment; `scripts/browser_check.py`; `scripts/verify_deployment.py`; `scripts/set_version.py`; visible version in page footer and `/health` | Local browser evidence must be interpreted using `evidence/VERIFICATION.md`. Docker deployment/update and database persistence across container replacement still require student execution (`E06`, `E12a`-`E14`). |

## Why the components meet the assignment

**Two infrastructure resources:** Terraform owns a Docker bridge network and a named database volume. Compose declares both as external and consumes them. The network gives the container its managed network attachment, while the volume preserves student data when the application container is replaced. They are used resources, not unrelated demonstration objects.

**Database service:** SQLite runs inside the Flask process and writes a file. A separate database-server container is not applicable to this stack. The database requirement is fulfilled by the application database and its persistent storage.

**Configuration tasks:** Ansible configures the actual local application/testing environment and the `.env` used by Compose. Its second unchanged run returned zero changes; this result was executed and recorded, not inferred from the playbook's intended behavior.

**Update demonstration:** Editing source does not update an existing Docker image. The execution guide therefore changes application code/version, tests it, rebuilds the image and recreates the service. The same external volume remains attached. The student's before/after browser and persistence evidence completes this requirement.

## Additional deliverables requested in the user prompt

| Requested item | Supplied location / completion rule |
| --- | --- |
| Architecture and consistent folder structure | `README.md`, `docs/architecture.mmd`, final report |
| Complete editable Flask/HTML/CSS/Bootstrap/SQLite implementation | `app/`, `wsgi.py`, dependency files; authentic local Bootstrap stylesheet and license |
| Full Git commands and account-specific manual steps | Setup/execution guide; supplied local Git history; student publishes under their own account |
| Workflow stage explanations | Report and execution guide; implemented workflow under `.github/workflows/ci.yml` |
| Commands and expected results | Execution guide and report; expected results are labeled separately from collected evidence |
| Professional report | Cover, introduction, objectives, tools, architecture, seven tasks, source explanations, tests, deployment, conclusion and references |
| Evidence checklist | `docs/SUBMISSION_CHECKLIST.md` |
| Honest execution claims | `evidence/VERIFICATION.md` and actual logs under `evidence/environment/` |
| Free local reproducibility | Ubuntu 24.04 / Windows WSL2 Ubuntu 24.04 with Docker Desktop WSL2 integration; no paid cloud deployment |

## Completion boundary

The source implementation, local application tests, local Git history, Ansible execution and idempotency, Compose configuration check, and Terraform initialization are delivered. A fully completed submission additionally needs the student's GitHub repository and successful hosted pipeline, successful Terraform validation and resource lifecycle commands, actual Docker image/container deployment, browser CRUD on that container, and the updated-container/persistent-data demonstration. These steps must be executed and evidenced rather than replaced with expected-output examples.
