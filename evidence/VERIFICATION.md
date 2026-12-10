# Verified execution record

Prepared for the 11 December 2026 session (Asia/Karachi). This record separates observed execution from the steps that must still run on the student's computer or GitHub account. Raw logs are retained under `evidence/environment/`.

## Observed results

| Item | Result | Evidence |
| --- | --- | --- |
| Python runtime | 3.12.16 | pytest header and tool-version record |
| pytest | **28 passed**, exit 0 | `environment/pytest.txt`, `pytest-results.xml` |
| Python syntax | Passed, exit 0 | `environment/python-compile.txt` |
| Ansible syntax | Passed, exit 0 | `environment/ansible-syntax-check.txt` |
| Ansible first execution | **ok=7 changed=4 unreachable=0 failed=0** | `environment/ansible-first-run.txt` |
| Ansible second execution | **ok=7 changed=0 unreachable=0 failed=0** | `environment/ansible-second-run.txt` |
| Compose configuration | Passed using Docker Compose 2.39.2 | `environment/compose-config.txt` |
| Terraform formatting | Passed | `environment/terraform-fmt.txt` |
| Terraform initialization | Passed; Docker provider 3.6.2 downloaded | `environment/terraform-init.txt`, tracked dependency lock |
| Local Git | Main/development/feature branches, four initial substantive commits, feature merge and promotion merge created | Git bundle; `environment/git-history.txt` |
| Live HTTP checks | Health and all four CRUD functions passed for 1.0.0 and 1.1.0 | `environment/native-http-update.txt` |
| Native update persistence | Sentinel student created via HTTP survived a fresh Gunicorn process and source update to 1.1.0 | Same log; `environment/native-gunicorn.txt` |

The actual Ansible executions omitted the optional Terraform extra-vars file and used committed defaults, because resources could not be provisioned here. No playbook or inputs changed between runs. The controller was installed in a temporary workspace environment; the playbook created the project's own `.venv`, installed dependencies and generated private configuration. Secrets and active runtime files are excluded from the delivery.

## Blocked or unexecuted requirements

| Item | Actual situation | Required completion step |
| --- | --- | --- |
| Terraform validate | Attempted, exit 1. Provider could not create an AF_UNIX RPC socket: `Operation not permitted` | Rerun in normal Ubuntu/WSL2 on the student's machine |
| Terraform plan/apply/output/destroy | Not executed; no provider RPC and no Docker daemon | Run all commands from the setup guide and save authentic output |
| Docker image build and container run | Not executed; no Docker daemon/socket was available | Build and deploy with local Docker Desktop/Engine |
| Container persistence/update | Not executed | Keep a student across `compose down/up` and across an updated image deployment |
| Browser verification | Real Chromium installation/launch attempted; blocked by Unix socket creation. No successful browser checks or screenshots | Run the supplied browser script or manually perform CRUD against the Compose deployment |
| GitHub repository/Actions | No student's remote repository or hosted run was created | Create/push the repository and capture the successful workflow URL and screenshot |

The native HTTP demonstration used Gunicorn and a real SQLite file. It was not a Docker deployment. HTTP responses do not establish browser layout correctness. Compose syntax validation does not establish container health. A configured Terraform application URL does not prove a running service.

## Browser attempt details

The system Chromium command was a wrapper without its underlying binary. Playwright's standard browser download returned HTTP 403. A normal fallback downloaded matching Chromium packages from the official Debian mirror and extracted them to scratch; all required shared libraries were present. The real browser then failed while creating its process-singleton Unix socket. Execution stopped at that restriction. The browser result JSON, text and installation-attempt summary preserve this outcome. Downloaded browser binaries are not part of the project.

## Remaining submission record

After running locally, add the actual repository URL, Actions run URL, machine/tool versions and screenshots to the report. Use `docs/SUBMISSION_CHECKLIST.md`. Keep the environment evidence labelled as supplied-workspace results; append the student's new results separately under `evidence/local/`.

The ZIP contains source, configuration, documentation and historical evidence. It contains no secret key, live student database, Python environment, downloaded provider binary, Terraform state or fabricated success screenshot.
