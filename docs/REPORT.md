# DevOps Assignment 2

## Cover page

**Student Management System: an end-to-end local DevOps implementation**

Bahria University, Karachi Campus

Course: DevOps (SEN-429)

Class: BSE-7, section: ____________________

Student: Mir Hamza

Enrollment number: ____________________

Course instructor: Engr. Muhammad Faisal

Semester: Fall 2026, marks: 10

Submission deadline: Sunday, 13 December 2026

Report prepared: 11 December 2026

GitHub repository URL: ____________________

Successful GitHub Actions run URL: ____________________

## 1. Introduction

This project implements a Student Management System and the engineering workflow around it. The application stores student names, email addresses, courses and semesters. A browser user can add a record, view the directory, edit a record and delete a record after confirmation. Flask handles HTTP requests, Bootstrap and custom CSS present the interface, and SQLite stores the data.

The DevOps workflow connects Git source control, GitHub Actions, automated tests, Docker, Terraform and Ansible. Each tool has a defined responsibility. Terraform provisions the network and database volume. Ansible prepares dependencies and private configuration. Compose creates and replaces the application container. This separation makes the deployment repeatable and makes it clear which tool owns each resource.

The attached SEN-429 Assignment 2 PDF is the primary requirement source. Its pages 2-4 define seven mandatory implementation tasks; page 1 requires individual implementation, editable source files and submission by 13 December 2026. The supplied project includes the actual editable implementation, an execution guide, a requirement matrix and an evidence checklist.

### 1.1 Execution status and scope

The application and configuration files have been implemented. In the supplied Linux workspace, 28 pytest tests passed, Ansible ran successfully twice with zero changes on the second run, Compose configuration validation passed, and Terraform initialization succeeded. Real HTTP CRUD checks passed against Gunicorn for releases 1.0.0 and 1.1.0; a student created before the update survived process replacement.

The workspace has no Docker daemon. Terraform validation was attempted but blocked when its provider tried to create a Unix communication socket. Chromium was also prevented from creating a required socket. Therefore Docker image execution, the Terraform lifecycle after initialization, browser verification and the hosted GitHub pipeline are recorded as pending local/account steps. Their expected outputs are explained below and are not presented as observed successes. The raw evidence is in `evidence/environment/`, with a consolidated record in `evidence/VERIFICATION.md`.

## 2. Objectives

- Implement and test all four student CRUD functions.
- Preserve source changes with meaningful commits and a feature-to-development merge.
- Run tests and build an application image automatically through GitHub Actions.
- Keep database records outside the replaceable container filesystem.
- Provision meaningful local Docker infrastructure through Terraform variables and outputs.
- Automate configuration with Ansible and demonstrate idempotency using two real runs.
- Deploy and update the application through Compose, with browser and persistence evidence collected on the student's machine.
- Explain the system well enough for an individual classroom demonstration.

## 3. Tools and technologies

| Component | Selected version or configuration | Purpose |
| --- | --- | --- |
| Python | 3.12 in CI and Docker; 3.12.16 observed locally | Application and automation runtime |
| Flask | 3.1.2 | Routing, templates, requests and sessions |
| SQLite | Python standard-library sqlite3 | Persistent local relational storage |
| Bootstrap | 5.3.8, vendored CSS and license | Responsive forms, buttons and tables |
| Gunicorn | 23.0.0; one worker, four threads | WSGI application server |
| pytest | 8.4.2 | Automated application tests |
| Git and GitHub | Git 2.56.1 observed; student GitHub account required | Version history, branches and hosted repository |
| GitHub Actions | Ubuntu 24.04 hosted runner | Checkout, Python setup, tests, image build and smoke check |
| Docker and Compose | Docker CLI 28.5.1 and Compose 2.39.2 checked locally | Image definition and deployment configuration |
| Terraform | 1.9.8 used locally; configuration accepts 1.6 through 1.x | Infrastructure planning and lifecycle management |
| Docker provider | kreuzwerker/docker 3.6.2, dependency lock included | Manage local Docker network and volume |
| Ansible | ansible-core 2.18.6 | Declarative local configuration and dependency installation |
| Playwright | 1.62.0, optional | Reusable browser verification on a machine with Chromium |

These are selected reproducibility baselines, not claims that every tool is the newest release. First-time setup downloads packages, a provider and a base image. After that, the web interface serves its CSS locally. SQLite is embedded in the application process, so it does not need a separate database server or container; this follows [SQLite's serverless architecture](https://sqlite.org/serverless.html). The assignment requests database services only where applicable.

## 4. System architecture and folder structure

The source workflow is: developer changes a feature branch, tests the change, merges it into `development`, and promotes it into `main`. Pushing a supported branch triggers GitHub Actions. The workflow checks out the source, selects Python 3.12, installs dependencies, runs pytest, builds the Docker image, and starts a disposable container for a health check.

The local deployment workflow is: Terraform creates the Docker network and volume; its output values are exported for Ansible; Ansible writes `.env`; Compose uses that configuration to start Gunicorn and Flask. The browser connects to the published localhost port. SQLite writes `/data/students.db`, and `/data` is mounted from the Terraform-managed volume.

![System architecture](architecture.png)

**Figure 1.** Implementation architecture. The hosted CI image build is a validation stage. Local Compose builds and deploys the same source separately; no automatic connection to the student's laptop is implied.

| Location | Main contents |
| --- | --- |
| `app/` | Application factory, routes, SQLite helpers/schema, CSRF, version file |
| `app/templates/` | Base layout, directory, shared add/edit form, delete confirmation, error page |
| `app/static/` | Custom styles and local Bootstrap assets |
| `tests/` | Fixtures and 28 executed test cases |
| `.github/workflows/ci.yml` | Automated CI stages |
| `Dockerfile`, `docker-compose.yml` | Image and runtime deployment |
| `terraform/` | Main configuration, variables, outputs, tfvars and provider lock |
| `ansible/` | Inventory, playbook, variables and environment template |
| `scripts/` | Version edit, live HTTP verification and optional browser check |
| `docs/` | This report, setup guide, requirement matrix, checklist and architecture source |
| `evidence/` | Actual verification record and environment logs |

### 4.1 Resource ownership

| Resource | Owner | Behavior on application replacement |
| --- | --- | --- |
| Docker bridge network | Terraform | Remains available to the recreated web container |
| SQLite named volume | Terraform | Preserves the student database |
| Web container | Docker Compose | May be replaced after a new image build |
| `.env` and persistent signing secret | Ansible | Reused on unchanged playbook runs |
| Application code and configuration templates | Git | Versioned and reviewed through commits |

Compose marks the network and volume as `external: true`. Docker's [Compose volume specification](https://docs.docker.com/reference/compose-file/volumes/) describes this external lifecycle. Compose expects these resources to exist; Terraform is responsible for creating and eventually destroying them.

## 5. Application source explanation

### 5.1 Factory and database

`app/__init__.py` defines `create_app(test_config=None)`. The factory reads `SECRET_KEY` and `DATABASE_PATH`, allows tests to replace configuration, initializes database support, registers routes and creates the schema if it does not already exist. This supports independent test applications with isolated databases. The pattern follows Flask's [application factory documentation](https://flask.palletsprojects.com/en/stable/patterns/appfactories/).

`app/db.py` opens one SQLite connection per request context and closes it during teardown. `app/schema.sql` creates the `students` table using `CREATE TABLE IF NOT EXISTS`, so application startup does not erase existing records. `id` is the primary key; email is unique; semester has a database-level range constraint. SQL values are passed using placeholders, rather than concatenated into query text.

| Column | Meaning | Validation |
| --- | --- | --- |
| `id` | Internal student record identifier | Integer primary key |
| `name` | Student's full name | 2-100 characters after trimming |
| `email` | Unique contact identifier | Basic email shape, maximum 254 characters, normalized lowercase |
| `course` | Course or degree | 2-100 characters after trimming |
| `semester` | Current semester | Integer from 1 through 8 |
| `created_at` | Creation timestamp | SQLite-generated timestamp |

### 5.2 Routes and user behavior

| URL | Methods | Behavior |
| --- | --- | --- |
| `/` | GET | Show the directory and total count |
| `/students/add` | GET, POST | Show the form, validate and insert a student |
| `/students/<id>/edit` | GET, POST | Load a student, validate and update its existing row |
| `/students/<id>/delete` | GET, POST | Show confirmation, then delete only on POST |
| `/health` | GET | Query SQLite and return health plus application version |

Successful writes redirect with HTTP 303, so refreshing the directory does not resubmit the form. Invalid input returns 422 and visible field errors. Duplicate email returns 409. Missing records return 404. The health endpoint returns 200 only when its database query succeeds and 503 when the schema is unavailable.

The shared add/edit form keeps field names and validation behavior consistent. The delete confirmation avoids deleting a record merely by following a GET link. Jinja escapes displayed values. The forms include a session-bound CSRF token checked by `app/security.py`; missing or forged tokens return 400. `wsgi.py` requires a nonempty signing secret for Gunicorn, while the factory's development default allows quick isolated experiments.

`app/version.py` supplies the release label shown in the footer and health response. `scripts/set_version.py` edits this source file and validates the release-number format. It is used for the visible deployment update.

## 6. Task 1 - Source code management

### 6.1 Actual local repository history

A local Git repository was created on `main`, followed by `development` and `feature/student-crud`. Four substantive commits were made, followed by a non-fast-forward feature merge into `development` and a promotion merge into `main`. The delivered Git bundle preserves those branches and commits. The release/update and documentation commits extend that history.

| Commit | Meaningful change |
| --- | --- |
| `13f0315` | Assignment architecture, README and repository conventions |
| `8b5f7ed` | Functional SQLite CRUD application and Bootstrap interface |
| `8c52dc6` | 28 tests, container files and automated build workflow |
| `d230d62` | Integrated Terraform, Ansible and Compose configuration |

These hashes are observed local commits, not GitHub run identifiers. The original implementation commits use `Assignment Demo` as their local author identity. The student sets their own identity before making subsequent changes. The bundle and setup instructions preserve history without implying that a remote repository already exists.

### 6.2 Commands used to construct the history

Run from an uninitialized copy of the source if reproducing the sequence yourself. A restored bundle clone already has this history, so do not run initialization again there.

```bash
git init -b main
git config user.name "Mir Hamza"
git config user.email "YOUR_GITHUB_VERIFIED_EMAIL"
git add .gitignore .gitattributes README.md
git commit -m "docs: define assignment architecture and repository conventions"
git switch -c development
git switch -c feature/student-crud
git add app requirements.txt wsgi.py
git commit -m "feat: implement validated SQLite student CRUD and Bootstrap interface"
git add tests pytest.ini requirements-dev.txt Dockerfile \
  docker-compose.yml .dockerignore .github/workflows/ci.yml
git commit -m "test: add 28 application tests and Docker build workflow"
git add terraform ansible ansible.cfg requirements-ansible.txt .env.example
git commit -m "ops: connect Terraform infrastructure to Ansible and Compose"
git switch development
git merge --no-ff feature/student-crud \
  -m "merge: integrate student CRUD feature into development"
git switch main
git merge --no-ff development \
  -m "merge: promote tested application and DevOps configuration"
git log --oneline --graph --decorate --all
```

### 6.3 GitHub account step

Create an empty repository named `student-management-devops` in the student's GitHub account. Add its actual URL and push the branches. Repository creation, authentication and remote execution require that account; no remote URL has been invented.

```bash
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/student-management-devops.git
git push -u origin main
git push -u origin development
git push -u origin feature/student-crud
git push origin --tags
```

Capture the repository URL, branch list, commit graph and merge. `.gitignore` excludes secrets, databases, Python environments, Terraform state/cache/plans and machine-specific exported variables. The editable Terraform example inputs and provider lock are tracked.

## 7. Task 2 - Build and continuous integration

The complete workflow is `.github/workflows/ci.yml`. It runs for pushes to `main`, `development` and `feature/**`, pull requests targeting main/development, and manual dispatch. GitHub's [Python workflow guide](https://docs.github.com/en/actions/tutorials/build-and-test-code/python) supports explicitly selecting Python and installing dependencies before testing.

| Stage | Implemented action or command | Why it is needed |
| --- | --- | --- |
| Checkout | `actions/checkout@v6` | Obtain the exact source revision being tested |
| Python setup | `actions/setup-python@v6`, Python 3.12 | Match the intended runtime and cache pip downloads |
| Install | `python -m pip install -r requirements-dev.txt` | Install Flask, Gunicorn and pytest |
| Syntax check | `python -m compileall -q app tests wsgi.py` | Detect Python syntax errors |
| Test | `python -m pytest -v --junitxml=test-results.xml` | Stop the job when an application assertion fails |
| Build | `docker build --tag student-management:${{ github.sha }} .` | Build the image from the tested source |
| Container smoke check | Start the image with a fresh volume; request `/health` | Check startup and first-mount database initialization |
| Cleanup | Always remove the test container and volume | Keep the disposable runner tidy even after a failure |
| Results artifact | `actions/upload-artifact@v4` | Retain the JUnit report for inspection |

Steps execute in order. An unsuccessful test prevents the later image build. The image tag includes the commit SHA, which associates the build with a specific source revision. The smoke test generates a temporary secret, mounts a fresh named volume at `/data`, and retries the health endpoint for startup readiness. It fails the workflow if the application never becomes healthy.

A successful hosted run has not been observed because the student's GitHub repository is not connected here. After pushing, open Actions, inspect every required stage, and save the run URL and screenshot. CI and local deployment have separate execution contexts: this workflow validates a disposable container on GitHub, while the student runs Compose against their local Docker daemon.

## 8. Task 3 - Automated testing and code quality

The tests use pytest and Flask's test client. `tests/conftest.py` supplies a temporary database, application, client, sample student and form helper. The form helper first obtains a valid CSRF token, so successful CRUD tests exercise the same protection as the browser. Each fixture keeps tests independent of the real deployed database. Flask documents this approach in [Testing Flask Applications](https://flask.palletsprojects.com/en/stable/testing/).

| Test group | What is asserted |
| --- | --- |
| Add | Successful redirect and exact persisted name, email and semester |
| View | Multiple students appear and the record count is correct |
| Update | The same row ID is retained while all edited values change |
| Delete | GET confirmation preserves the row; POST removes it |
| Invalid input | Nine invalid field cases return 422 without insertion |
| Duplicate data | Case-insensitive duplicate email returns 409; failed edit preserves previous data |
| Missing records | Three absent routes/records return 404 |
| Form protection | Missing, forged and non-ASCII forged CSRF values return 400 |
| Output and SQL safety | HTML is escaped and SQL-like input remains stored data |
| Normalization | Whitespace is trimmed and email is lowercase |
| Health | Healthy schema returns 200; missing table returns 503 |
| Persistence | Recreating the app against the same database retains records |
| Database constraint | Direct insertion of semester 9 fails |

Run from project root after Ansible installs the application environment:

```bash
.venv/bin/python -m pytest -v \
  --junitxml=evidence/local/pytest-results.xml
```

**Observed result: 28 tests passed, exit code 0.** Raw output and JUnit XML are included in `evidence/environment/pytest.txt` and `pytest-results.xml`. The count includes parameterized cases. It is an executed result, not a proposed test list. A repeat on unchanged source is expected to pass; results on a changed source revision must be checked independently.

## 9. Task 4 - Containerization

### 9.1 Image design

The Dockerfile starts from `python:3.12-slim`. It copies and installs runtime dependencies before application code, allowing dependency layers to be reused after a source edit. It creates a dedicated user with UID/GID 10001 and prepares `/data` with matching ownership. The server runs as that user. A Python-standard-library health check requests `/health`, so the runtime image does not need a separate curl installation.

The image copies only the application and WSGI entry point, and runs Gunicorn with one worker and four threads on port 5000. `.dockerignore` excludes local secrets, runtime data, tests, documentation, caches, Terraform state and other unnecessary build context. Docker's [volume documentation](https://docs.docker.com/engine/storage/volumes/) explains how an empty mounted volume can receive existing image-directory content and how named volumes persist independently of container replacement.

### 9.2 Compose runtime

The `web` service uses the image built from the project root. Host `127.0.0.1:5000` maps to container port 5000 by default. The environment contains a generated signing secret and `DATABASE_PATH=/data/students.db`. The `student_data` mount and `student_network` attachment refer to Terraform outputs through `.env`.

```bash
docker compose config --quiet
docker compose build web
docker compose up -d --wait --wait-timeout 120
docker compose ps
docker compose logs --tail=50 web
docker compose port web 5000
docker inspect "$(docker compose ps -q web)" \
  --format '{{.State.Status}} {{.State.Health.Status}}'
docker inspect "$(docker compose ps -q web)" --format '{{json .Mounts}}'
docker compose stop
docker compose start --wait
docker compose down
```

These commands run from project root after Terraform and Ansible. `stop` leaves the container available to start. `down` removes the web container but retains the external infrastructure. `up --wait` waits for running/healthy status; see the [Compose up reference](https://docs.docker.com/reference/cli/docker/compose/up/).

**Observed here:** `docker compose config --quiet` exited successfully with a real Compose CLI. **Pending locally:** image build, running container, health, port, mounted volume and restart-persistence evidence. A configuration parse is not evidence that a container ran.

## 10. Task 5 - Infrastructure as Code

The Terraform implementation contains four requested editable files plus the generated provider lock:

| File | Responsibility |
| --- | --- |
| `main.tf` | Terraform/provider constraints, Docker connection, bridge network and named volume |
| `variables.tf` | Docker socket, network name, volume name and host port, with input validation |
| `terraform.tfvars` | Editable values for the local demonstration |
| `outputs.tf` | Network name, volume name, application URL and the map consumed by Ansible |
| `.terraform.lock.hcl` | Provider version and integrity hashes selected during initialization |

The two meaningful resources are `docker_network.application` and `docker_volume.database`. Both support the actual application. The first provides its named network; the second holds student data across container replacement. Terraform does not also manage the Compose container, which would give two tools ownership of the same container.

Run from project root:

```bash
terraform -chdir=terraform init
terraform -chdir=terraform fmt -check
terraform -chdir=terraform validate
terraform -chdir=terraform plan -out=deployment.tfplan
terraform -chdir=terraform apply deployment.tfplan
terraform -chdir=terraform output
terraform -chdir=terraform output -json ansible_vars \
  > ansible/terraform-vars.json
```

| Command | Purpose | Expected result on a working local Docker installation |
| --- | --- | --- |
| `init` | Download the provider and initialize the directory | Provider installed and lock file available |
| `validate` | Check configuration structure against provider schemas | Configuration is valid |
| `plan` | Compare declared resources with state and Docker | First run proposes two resources to add |
| `apply` | Execute the saved plan | Network and volume created |
| `output` | Read configured values from state | Actual resource names and application URL displayed |
| `destroy` | Remove the resources Terraform owns | Network and volume removed after Compose is stopped |

The purpose and lifecycle follow the official [Terraform Docker tutorials](https://developer.hashicorp.com/terraform/tutorials/docker-get-started). `terraform output` can display an application URL before the container exists; that URL is configuration information, not proof of readiness.

**Observed here:** formatting and initialization passed; provider 3.6.2 and its lock file were obtained. **Validation attempt:** failed before provider communication completed because creating an AF_UNIX socket returned `Operation not permitted`. This is preserved in the validation logs. Plan, apply, output and destroy were not executed here and remain required student-machine evidence.

After collecting deployment and update screenshots, stop Compose before cleanup:

```bash
docker compose down
terraform -chdir=terraform destroy
```

Read the destroy plan and enter `yes` for the assignment resources. Destruction deletes the managed volume and the records inside it. The setup guide includes a SQLite backup procedure. Keep Terraform state on the local computer until cleanup is complete; it identifies the managed resources.

## 11. Task 6 - Configuration management

The inventory defines `localhost` in the `local` group with a local connection. The playbook uses the Ansible controller's interpreter, does not require SSH, and does not request privilege escalation. OS-level prerequisites such as Python and Docker are installed separately. The controller itself is installed in `.ansible-venv`, while Ansible manages the application's `.venv`.

| Configuration task | Implementation | Idempotent behavior |
| --- | --- | --- |
| Runtime directories | `ansible.builtin.file`, explicit modes | Existing correct directories remain unchanged |
| Python environment | `python -m venv`, guarded by `creates` | Existing environment is retained |
| Application/test dependencies | `ansible.builtin.pip`, requirements file, `state: present` | Already installed requirements do not need reinstalling |
| Persistent signing secret | Password lookup saved in `.secrets/flask-secret` | Later runs reuse the same value |
| Application environment | `ansible.builtin.template` writes mode-0600 `.env` | Identical rendered content remains unchanged |

The dependency task follows Ansible's [pip module documentation](https://docs.ansible.com/projects/ansible-core/2.18/collections/ansible/builtin/pip_module.html). Secret-bearing tasks use `no_log`, and template differences are not displayed. The supplied project does not contain the generated secret.

After exporting real Terraform outputs, run the same command twice from project root:

```bash
.ansible-venv/bin/ansible-playbook -i ansible/inventory.ini \
  ansible/playbook.yml -e @ansible/terraform-vars.json
.ansible-venv/bin/ansible-playbook -i ansible/inventory.ini \
  ansible/playbook.yml -e @ansible/terraform-vars.json
```

For the actual workspace verification, Terraform-created resources were unavailable, so both runs used the checked-in default variables by omitting the extra-vars argument. Those defaults match the supplied tfvars. This still exercises the complete configuration playbook and its real dependency/environment changes; it does not claim that Terraform outputs were generated locally.

**Actual first recap:** `ok=7 changed=4 unreachable=0 failed=0`.

**Actual second recap:** `ok=7 changed=0 unreachable=0 failed=0`.

The second run proves idempotency for the unchanged inputs and prepared machine. The playbook uses state checks rather than suppressing its change count. The full output of both executions is included.

## 12. Task 7 - Deployment, browser checks and update

### 12.1 First deployment

Complete Terraform provisioning, export its output values, run Ansible, run pytest and then build/start Compose. Open `http://localhost:5000` on the same computer. The setup guide provides WSL2 and Docker Desktop instructions for Windows users.

For browser acceptance, create `Mir Hamza / hamza@example.com / Software Engineering / semester 7`, confirm the row in the directory, edit the course or semester, and delete a disposable row through the confirmation screen. Capture each result with the browser URL visible. The application has all four implementations, and pytest plus real HTTP verification exercised them. Browser rendering itself remains to be verified on the student's machine because Chromium could not create its required IPC socket here.

The optional `scripts/browser_check.py` performs these operations through Playwright and saves genuine screenshots when a browser is available. It records the actual deployment label, version, checks and errors. Its current environment record honestly contains a failed browser launch and no screenshots; it does not synthesize evidence.

### 12.2 Actual native update verification

A real Gunicorn process served version 1.0.0 in the workspace. The live HTTP script passed health, add, view, update and delete. A separate sentinel student was created through HTTP. The process was stopped, `scripts/set_version.py 1.1.0` changed the application source, and a new Gunicorn process started against the same SQLite file. The live HTTP checks passed again, `/health` reported 1.1.0, and the sentinel student was still present. Cleanup removed only the test records.

This proves source-update behavior and SQLite persistence across native process replacement. It is clearly labelled native evidence in `evidence/environment/native-http-update.txt`. It does not establish that Docker rebuilt an image or preserved a mounted volume; those are the remaining container-level acceptance checks.

### 12.3 Student-machine updated deployment

The supplied release is 1.1.0. Leave a student in the running Compose application, then create release 1.2.0:

```bash
git switch development
git switch -c feature/release-1-2
.venv/bin/python scripts/set_version.py 1.2.0
.venv/bin/python -m pytest -v
git add app/version.py
git commit -m "feat: publish visible application release 1.2.0"
git switch development
git merge --no-ff feature/release-1-2 \
  -m "merge: integrate the release update"
git switch main
git merge --no-ff development -m "merge: promote release 1.2.0"
docker compose build web
docker compose up -d --force-recreate --wait --wait-timeout 120
curl --fail http://localhost:5000/health
.venv/bin/python scripts/verify_deployment.py --expected-version 1.2.0
```

Refresh the browser and confirm version 1.2.0 plus the original student. Capture the changed source, commit, rebuild, healthy service, updated page and surviving record. Push the branch changes to the student's GitHub repository and inspect the new workflow run. No data-volume deletion is part of an application upgrade.

## 13. Verification results and evidence

| Verification | Actual result | Evidence or remaining action |
| --- | --- | --- |
| Local Git branches and merges | Completed | Preserved in bundle and `git-history.txt` |
| pytest | 28 passed | Text log and JUnit XML |
| Python syntax compilation | Passed | `python-compile.txt` |
| Live HTTP CRUD | Passed for 1.0.0 and 1.1.0 | `native-http-update.txt` |
| Native update persistence | Passed | Same file and sentinel student across server replacement |
| Ansible syntax and two runs | Passed; second run changed=0 | Syntax, first-run and second-run logs |
| Compose configuration | Passed | `compose-config.txt`; no container started |
| Terraform fmt/init | Passed | Logs and provider lock |
| Terraform validate | Blocked by workspace socket permission | Failure log included; rerun locally |
| Terraform plan/apply/output/destroy | Pending | Execute against local Docker and capture output |
| Docker build/deploy/update | Pending | Execute Compose stages on local Docker |
| Browser CRUD/screenshots | Blocked here; pending locally | Genuine browser failure record included |
| Hosted GitHub workflow | Pending | Push to student repository and capture a successful run |

The report makes no claim of a green hosted pipeline, successful Terraform provisioning or running Docker deployment. Complete the pending entries with actual machine/account evidence before submission. The provided expected outputs are acceptance criteria for those executions.

## 14. Submission evidence checklist

The full checklist is `docs/SUBMISSION_CHECKLIST.md`. It defines exact filenames under `evidence/local/screenshots/` for the following evidence:

- Repository URL, source files, three required branches, meaningful commits and merge graph.
- Successful GitHub Actions stages, including pytest and Docker image build.
- Actual local pytest output.
- Docker image build, healthy service, host port, network and persistent mount.
- Terraform init, validate, plan, apply, output and destroy.
- Two Ansible recaps with an unchanged second run reporting zero changes.
- Browser add, view, update and delete results.
- Version before and after rebuild/redeployment and the surviving student record.

Submit source files, the report, authentic screenshots and text logs together. Fill the enrollment number, section, actual repository URL and workflow URL on the cover. Keep `.env`, `.secrets`, active databases, virtual environments, provider cache and local state/plan files out of Git. Preserve the provider lock and the editable example `terraform.tfvars`.

## 15. Conclusion

The project provides a functional, tested Student Management System and a complete set of editable DevOps configurations. The tools are connected through real deployment inputs: Terraform owns a network and persistent volume, Ansible prepares the environment, Compose uses those resources, and GitHub Actions tests and builds the source revision. Local tests, native HTTP checks and Ansible idempotency have been executed successfully and preserved as evidence.

The remaining demonstration work is explicitly identified: publish the repository, obtain a successful hosted run, and execute Terraform, Docker and browser acceptance on the student's Docker-capable machine. Once those evidence items are collected, the submission will demonstrate all seven mandatory tasks using local infrastructure without paid cloud resources.

## 16. References

1. Bahria University, Karachi Campus. DevOps SEN-429, Assignment 2, Fall 2026. User-supplied PDF, pages 1-4. Primary assignment requirements.
2. Pallets. [Application Factories](https://flask.palletsprojects.com/en/stable/patterns/appfactories/) and [Testing Flask Applications](https://flask.palletsprojects.com/en/stable/testing/).
3. SQLite. [SQLite Is Serverless](https://sqlite.org/serverless.html).
4. GitHub. [Building and testing Python](https://docs.github.com/en/actions/tutorials/build-and-test-code/python).
5. Docker. [Volumes](https://docs.docker.com/engine/storage/volumes/), [Compose volume specification](https://docs.docker.com/reference/compose-file/volumes/), and [Compose up](https://docs.docker.com/reference/cli/docker/compose/up/).
6. HashiCorp. [Get Started with Docker](https://developer.hashicorp.com/terraform/tutorials/docker-get-started).
7. kreuzwerker. [Docker provider 3.6.2](https://registry.terraform.io/providers/kreuzwerker/docker/3.6.2).
8. Ansible. [ansible.builtin.pip module](https://docs.ansible.com/projects/ansible-core/2.18/collections/ansible/builtin/pip_module.html).
9. Microsoft. [Install Linux on Windows with WSL](https://learn.microsoft.com/en-us/windows/wsl/install).
10. Docker. [Docker Desktop WSL2 backend](https://docs.docker.com/desktop/features/wsl/).

