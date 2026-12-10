# Setup and demonstration guide

## 1. Choose the supported local environment

Use **Ubuntu 24.04**, either directly or through **WSL2 on Windows**. Ubuntu 24.04 supplies Python 3.12, which matches the application image and CI job. The Ansible controller runs in Linux. Execute the project commands in the Ubuntu terminal, not Windows Command Prompt or PowerShell. The first WSL installation commands below are the exception.

On Windows, open **PowerShell as administrator**:

```powershell
wsl --install -d Ubuntu-24.04
wsl --update
wsl --list --verbose
```

Restart if Windows requests it, open Ubuntu 24.04, and complete its username/password setup. Install [Docker Desktop for Windows](https://docs.docker.com/desktop/setup/install/windows-install/) and start it. Select the **WSL 2 based engine**, Linux containers, and enable **Settings > Resources > WSL Integration > Ubuntu-24.04**. Docker's [WSL integration guide](https://docs.docker.com/desktop/features/wsl/) explains these settings. This project uses the Unix Docker socket; choose the WSL2 engine rather than the Docker VMM backend that does not expose that socket inside WSL.

On native Ubuntu, install Docker Engine and the Compose plugin using Docker's [Ubuntu installation instructions](https://docs.docker.com/engine/install/ubuntu/). On WSL with Docker Desktop, use Desktop's integration; do not install a competing daemon inside Ubuntu.

In **Ubuntu**, install the small prerequisite set:

```bash
sudo apt-get update
sudo apt-get install -y git curl unzip python3 python3-venv python3-pip
python3 --version
git --version
docker version
docker compose version
docker info
```

`docker info` must show a working server before Terraform or container commands can succeed. A CLI version alone does not establish that the Docker daemon is running. These commands require internet access for the initial downloads. The application serves Bootstrap locally after setup.

## 2. Extract the package and restore the Git history

The ZIP contains a ready-to-read source folder and a Git bundle preserving the real local branches, commits and merges. Use the bundle for your working repository so the branch evidence survives extraction. Replace `YOUR_WINDOWS_USER` with the Windows account folder name in the example below.

```bash
mkdir -p ~/devops-assignment
unzip /mnt/c/Users/YOUR_WINDOWS_USER/Downloads/DevOps_Assignment_2.zip \
  -d ~/devops-assignment
cd ~/devops-assignment/DevOps_Assignment_2
git clone student-management-devops.bundle student-management-working
cd student-management-working
git branch development origin/development
git branch feature/student-crud origin/feature/student-crud
git remote remove origin
git switch main
git config user.name "Mir Hamza"
git config user.email "YOUR_GITHUB_VERIFIED_EMAIL"
git log --oneline --graph --decorate --all
git branch --list
```

The earlier local commits use the explicit demonstration identity `Assignment Demo`. Set your own verified email before making your own commits. No GitHub account or remote repository is bundled. From this point, **project root** means the `student-management-working` directory containing `Dockerfile` and `README.md`.

If you only want to inspect the source before restoring history, open the supplied `student-management-devops/` directory. Do not run `git init` inside the bundle clone; it is already a Git repository.

## 3. Install Terraform and the Ansible controller

The project accepts Terraform 1.6 through 1.x. These commands install the known classroom baseline **1.9.8** on Linux x86-64 or ARM64, verifying its SHA-256 against the official checksum file. They run from project root and use a temporary download directory.

```bash
TF_VERSION=1.9.8
case "$(uname -m)" in
  x86_64) TF_ARCH=amd64 ;;
  aarch64|arm64) TF_ARCH=arm64 ;;
  *) echo "Use the Terraform installer for this CPU architecture"; exit 1 ;;
esac
TF_DOWNLOAD_DIR=$(mktemp -d)
curl -fL "https://releases.hashicorp.com/terraform/${TF_VERSION}/terraform_${TF_VERSION}_linux_${TF_ARCH}.zip" \
  -o "${TF_DOWNLOAD_DIR}/terraform.zip"
curl -fL "https://releases.hashicorp.com/terraform/${TF_VERSION}/terraform_${TF_VERSION}_SHA256SUMS" \
  -o "${TF_DOWNLOAD_DIR}/SHA256SUMS"
TF_EXPECTED=$(awk -v f="terraform_${TF_VERSION}_linux_${TF_ARCH}.zip" \
  '$2 == f {print $1}' "${TF_DOWNLOAD_DIR}/SHA256SUMS")
test -n "$TF_EXPECTED"
printf '%s  %s\n' "$TF_EXPECTED" "${TF_DOWNLOAD_DIR}/terraform.zip" \
  | sha256sum --check
unzip "${TF_DOWNLOAD_DIR}/terraform.zip" -d "$TF_DOWNLOAD_DIR"
sudo install -m 0755 "${TF_DOWNLOAD_DIR}/terraform" /usr/local/bin/terraform
terraform version
```

Alternative installers are documented in the official [Terraform installation guide](https://developer.hashicorp.com/terraform/install). Keep provider version `3.6.2` and the supplied `.terraform.lock.hcl` unless deliberately upgrading and testing them.

Install the Ansible controller in its own environment. Ansible will create a separate `.venv` for the application later.

```bash
python3 -m venv .ansible-venv
.ansible-venv/bin/python -m pip install -r requirements-ansible.txt
.ansible-venv/bin/ansible-playbook --version
mkdir -p evidence/local
set -o pipefail
```

## 4. Provision the actual application infrastructure

Run from project root. `-chdir=terraform` tells Terraform where the configuration and state belong, so there is no need to repeatedly change directories.

```bash
terraform -chdir=terraform init -no-color \
  2>&1 | tee evidence/local/E07a-terraform-init.txt
terraform -chdir=terraform fmt -check
terraform -chdir=terraform validate -no-color \
  2>&1 | tee evidence/local/E07b-terraform-validate.txt
terraform -chdir=terraform plan -no-color -out=deployment.tfplan \
  2>&1 | tee evidence/local/E08a-terraform-plan.txt
terraform -chdir=terraform apply -no-color deployment.tfplan \
  2>&1 | tee evidence/local/E08b-terraform-apply.txt
terraform -chdir=terraform output -no-color \
  | tee evidence/local/E09-terraform-output.txt
terraform -chdir=terraform output -json ansible_vars \
  > ansible/terraform-vars.json
```

Stop at the first failing command and fix the reported cause. On a first successful run, expect **2 resources to add**: `docker_network.application` and `docker_volume.database`. `apply` creates them, while `output` shows their names, the browser URL and values for Ansible. These are expected results, not a claim that they have run on your computer. A second successful plan should propose no changes if the configuration and resources are unchanged.

For a port conflict, edit `host_port` in `terraform/terraform.tfvars`, for example `5001`. Apply again, export `ansible_vars` again, and rerun Ansible. For native rootless Docker, set `docker_host` to that installation's actual socket path; the default is the integrated WSL2/rootful Unix socket.

## 5. Configure the application and prove Ansible idempotency

Both executions use the same playbook and input values:

```bash
.ansible-venv/bin/ansible-playbook -i ansible/inventory.ini \
  ansible/playbook.yml -e @ansible/terraform-vars.json \
  | tee evidence/local/E10-ansible-first.txt
.ansible-venv/bin/ansible-playbook -i ansible/inventory.ini \
  ansible/playbook.yml -e @ansible/terraform-vars.json \
  | tee evidence/local/E11-ansible-second.txt
```

The playbook creates runtime directories, creates `.venv`, installs Flask/Gunicorn/pytest, and renders `.env` using a persistent random signing secret. It uses `creates`, `state: present`, file permissions and template comparison to decide whether changes are necessary. It does not hide changes using `changed_when: false`.

Expect changes on a fresh first run. The unchanged second run must show **`changed=0`, `unreachable=0`, `failed=0`**. Capture both recap lines. Do not delete `.venv`, `.env` or `.secrets` between these two runs. The generated secret is reused, so reconfiguration does not invalidate all sessions. Do not upload `.env` or `.secrets`.

To test the application before Docker is available, run the same playbook without `-e @ansible/terraform-vars.json`; its defaults match the supplied Terraform variables. For final deployment, export the real Terraform outputs and use the commands above.

## 6. Execute the automated tests

```bash
.venv/bin/python -m pytest -v \
  --junitxml=evidence/local/pytest-results.xml \
  | tee evidence/local/E04-pytest.txt
```

Expected result for the supplied code is **28 passed**. The suite creates a separate temporary SQLite database per test fixture, and does not touch the deployed database. Read the actual terminal output; if your edited code fails, fix it before deployment. The CI workflow executes the same test suite automatically.

## 7. Build and deploy with Docker Compose

```bash
docker compose config --quiet
docker compose build web 2>&1 | tee evidence/local/E05-docker-build.txt
docker compose up -d --wait --wait-timeout 120
docker compose ps | tee evidence/local/E06-compose-status.txt
docker compose logs --tail=50 web
curl --fail http://localhost:5000/health
.venv/bin/python scripts/verify_deployment.py --expected-version 1.1.0
```

Use the configured port if you changed `5000`; for example, run `.venv/bin/python scripts/verify_deployment.py --base-url http://localhost:5001 --expected-version 1.1.0`. `--wait` returns only after the service is running and healthy, or fails after its timeout. `config --quiet` checks the rendered Compose configuration without displaying the secret. The image is called `student-management:local`. It runs Gunicorn on container port `5000`, published only to `127.0.0.1` on the host.

Expected health JSON for this delivered release:

```json
{"database":"ok","status":"ok","version":"1.1.0"}
```

JSON key order may differ. The HTTP smoke script checks health and all four CRUD operations using a uniquely named temporary student, then removes that record. It does not replace the required browser demonstration.

Useful inspection and lifecycle commands:

```bash
docker image inspect student-management:local --format '{{.Id}}'
docker compose images
docker compose port web 5000
docker inspect "$(docker compose ps -q web)" \
  --format '{{.State.Status}} {{.State.Health.Status}}'
docker inspect "$(docker compose ps -q web)" --format '{{json .Mounts}}'
docker network inspect "$(terraform -chdir=terraform output -raw network_name)"
docker volume inspect "$(terraform -chdir=terraform output -raw volume_name)"
docker compose stop
docker compose start --wait
docker compose down
docker compose up -d --wait --wait-timeout 120
```

`stop` keeps the existing container. `down` removes the application container; the external Terraform-managed network and volume remain. The final `up` recreates the container using the same database volume. Add a student before `down` and confirm that the student is still present after `up` to prove container-level persistence on your machine.

For a standalone Dockerfile demonstration after the Ansible and Terraform stages, stop Compose first so port 5000 is free. The example below uses the default infrastructure names. Adapt them if you changed the Terraform variables.

```bash
docker compose down
docker build -t student-management:manual .
docker run -d --name student-manual --init \
  --env-file .env --env DATABASE_PATH=/data/students.db \
  --publish 127.0.0.1:5000:5000 \
  --network student-mgmt-network \
  --mount type=volume,source=student-mgmt-data,target=/data \
  student-management:manual
docker logs student-manual
docker stop student-manual
docker rm student-manual
docker compose up -d --wait --wait-timeout 120
```

## 8. Verify all four functions in a browser

Open `http://localhost:5000` in Chrome or Edge on the same computer. In WSL2 with Docker Desktop, use the Windows browser.

1. **Add:** select **Add student**, enter `Mir Hamza`, `hamza@example.com`, `Software Engineering`, and semester `7`; submit. Expect a success message and a new row.
2. **View:** return to the directory. Confirm the same name, email, course and semester. Add a second fictional student to show multiple rows.
3. **Update:** select **Edit** for the first student, change the semester to `8` and the course to `DevOps Engineering`, then select **Save changes**. Confirm the updated row.
4. **Delete:** select **Delete** for a disposable student. Review the confirmation screen, confirm deletion, and verify that only that row disappeared.

Capture screenshots showing the address bar and the relevant result. Use fictional data for the demonstration. Native HTTP checks and browser failure logs are included; capture your own browser screenshots after Compose starts for the deployment requirement.

Optional browser automation, after normal deployment:

```bash
.venv/bin/python -m pip install -r requirements-browser.txt
.venv/bin/python -m playwright install chromium
.venv/bin/python scripts/browser_check.py \
  --base-url http://localhost:5000 \
  --deployment-label "Local Docker Compose" \
  --output-dir evidence/local/browser
```

Run `--help` for any additional options. This optional test is separate from the normal pytest dependency set.

## 9. Update application code and redeploy

The delivered source is release **1.1.0**. The following creates **1.2.0** by changing the Python source used for the visible footer and health endpoint. Keep a student in the database before updating.

```bash
git switch development
git switch -c feature/release-1-2
.venv/bin/python scripts/set_version.py 1.2.0
git diff -- app/version.py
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

Refresh the browser, confirm version `1.2.0` in the footer, and confirm your existing student still appears. Capture the earlier version, new commit, build, healthy status and updated page. The unchanged named volume is what preserves the records. Merely refreshing the browser after editing source will not change the existing image; rebuild and recreate it.

To demonstrate a rollback without deleting database files, use `scripts/set_version.py 1.1.0`, commit that deliberate source change, rebuild, and recreate. This example changes no database schema; a real schema-changing release would also need a migration/rollback plan.

## 10. Create your GitHub repository and run the hosted pipeline

This step requires your GitHub account. Sign in to GitHub, select **New repository**, name it `student-management-devops`, choose the visibility required by your instructor, and create an **empty** repository without a generated README, license or .gitignore. You already have those source files and a local history. Authenticate Git with GitHub's supported credential manager, GitHub CLI login, or SSH; do not put tokens in source files.

Replace the username in the URL, then run from project root:

```bash
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/student-management-devops.git
git remote -v
git push -u origin main
git push -u origin development
git push -u origin feature/student-crud
git push origin --tags
```

If you completed the update example, also push its feature branch:

```bash
git push -u origin feature/release-1-2
```

Open the repository's **Actions** tab, open **Student Management CI**, and inspect the run for the relevant commit. Capture the successful checkout, Python setup, dependency installation, pytest, image-build and container smoke steps. The workflow uploads `pytest-results` as a downloadable JUnit artifact. If the run fails, open the failing step, fix the code, commit and push again. Record the actual repository and run URLs in your report.

The hosted job implements CI plus a disposable container verification. It does not automatically deploy to your laptop: a GitHub-hosted runner cannot access your local Docker daemon. Docker Compose is the explicitly executed deployment stage required by the assignment.

## 11. Capture evidence, back up, and demonstrate destruction

Use `docs/SUBMISSION_CHECKLIST.md`. Screenshots support the editable source, tests and logs; they are not substitutes for them. Review screenshots before upload so they do not display `.env`, tokens or secret values.

Before the required `terraform destroy`, optionally save an SQLite-consistent backup while the app is running:

```bash
mkdir -p backups
docker compose exec -T web python -c \
  "import sqlite3; s=sqlite3.connect('/data/students.db'); d=sqlite3.connect('/data/students-backup.db'); s.backup(d); d.close(); s.close()"
docker compose cp web:/data/students-backup.db backups/students-backup.db
docker compose down
terraform -chdir=terraform destroy -no-color \
  2>&1 | tee evidence/local/E15-terraform-destroy.txt
```

Read the destroy plan and type `yes` only for the assignment resources. **Destroy removes the managed database volume and its records.** Run it after collecting the deployment and update evidence. Keep `terraform.tfstate` locally until cleanup completes; Terraform uses it to know what it owns. The state and backup are not part of the public repository.

To leave the application ready for a later presentation, run `terraform apply`, export `ansible_vars`, run Ansible, and deploy Compose again. Destruction creates a fresh empty volume on the next apply; it does not restore data from the optional backup automatically.

## 12. Troubleshooting

| Symptom | Next action |
| --- | --- |
| `docker: command not found` in WSL | Start Docker Desktop and enable integration for the exact Ubuntu distribution. Reopen the terminal. |
| Docker CLI works but Terraform cannot find `/var/run/docker.sock` | Verify the WSL2 engine and full distribution integration. Check `docker info` and the configured Terraform `docker_host`. |
| External network or volume does not exist | Run Terraform apply successfully before Compose. Export outputs and rerun Ansible if names changed. |
| `SECRET_KEY` missing | Run the Ansible playbook from project root. For native Gunicorn, explicitly export `.env` as shown below. |
| Address already in use | Stop the other service or change `host_port`, reapply, re-export outputs and rerun Ansible. |
| SQLite cannot write `/data` | Inspect the mount and container user. A fresh named volume receives the image's `/data` ownership. Do not replace it with an arbitrary root-owned host directory. Back up existing data before changing ownership or replacing volumes. |
| Ansible changes on the second run | Compare inputs and files. Do not delete generated resources between runs. Correct the task rather than suppressing change reporting. |
| Ansible warns that configuration is ignored in a world-writable directory | Work under the Ubuntu home directory, not a Windows-mounted folder with unsuitable permissions. |
| New version does not appear | Check `git diff`, rebuild the image, recreate the container, and inspect `/health`. |
| Terraform provider cannot create an RPC socket in a restricted online sandbox | Run Terraform in your normal Ubuntu/WSL2 terminal. The included workspace failure log documents this environment restriction. |

For native application development only, use a separate local database and explicitly load the environment:

```bash
set -a
. ./.env
set +a
export DATABASE_PATH="$PWD/instance/students.db"
.venv/bin/gunicorn --bind 127.0.0.1:5000 --workers 1 --threads 4 wsgi:app
```

Stop the foreground native server with Ctrl+C before running Compose on the same port. Native execution is useful for debugging, but the final Task 7 evidence must show the container deployment.

