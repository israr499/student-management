# Submission checklist

**Bahria University, Karachi Campus**  
**DevOps (SEN-429), Assignment 2, Fall 2026**  
Class: BSE-7, section to be entered by the student  
Instructor: Engr. Muhammad Faisal  
Marks: 10  
Submission deadline: **Sunday, 13 December 2026**

The attached assignment requires editable source and authentic execution evidence. Screenshots alone are insufficient. This checklist distinguishes evidence already collected in the supplied environment from the student-machine and GitHub evidence still required. The authoritative execution record is [`evidence/VERIFICATION.md`](../evidence/VERIFICATION.md).

## 1. Complete the submission details

- [ ] Enter your enrollment number and BSE-7 section on the report cover.
- [ ] Add the URL of the repository in **your GitHub account** to the report.
- [ ] Confirm `main`, `development`, and `feature/student-crud` are visible in that repository.
- [ ] Confirm the Git history contains at least three meaningful commits and a feature-into-development merge.
- [ ] Submit the editable project, completed report, and screenshots/logs together.
- [ ] Review and understand the implementation so you can demonstrate it individually.

The supplied local history already contains four substantive commits and both required-feature and release-integration merge commits. Preserve it using the supplied Git bundle and setup instructions. A source-only ZIP import would not preserve that history by itself.

## 2. Current verification status

| Check | Actual status in the supplied environment |
| --- | --- |
| Automated application tests | **28 passed**; see `evidence/environment/pytest.txt` and `pytest-results.xml` |
| Ansible first run | **ok=7, changed=4, failed=0** |
| Ansible second run, unchanged inputs | **ok=7, changed=0, failed=0**; idempotency demonstrated |
| Compose configuration | `docker compose config --quiet` passed with Compose 2.39.2; this does not start containers |
| Terraform formatting and initialization | Passed; provider 3.6.2 downloaded and dependency lock file generated |
| Terraform validation | Attempted but blocked: the environment denied the provider's Unix communication socket; **not a successful validation** |
| Terraform plan/apply/output/destroy | Not executed; must be captured on the student's Docker-capable machine |
| Docker image build and Compose deployment | Not executed; no Docker daemon was available |
| Hosted GitHub Actions | Not executed; requires the student's repository/account |
| Local browser checks | Consult `evidence/VERIFICATION.md` for the final recorded result; local-process checks do not prove Docker deployment |

Run the project yourself and capture the remaining evidence below. Screenshots of the supplied logs establish what happened in this environment; they should not be relabeled as executions on your computer.

## 3. Screenshot filenames and acceptance criteria

Save your captures under `evidence/local/screenshots/`. The filenames below are a submission convention, not a claim that those screenshots already exist. Capture commands and relevant output clearly, and retain the text logs beside them.

| Done | Filename | What the screenshot must show | Task |
| --- | --- | --- | --- |
| [ ] | `E01_github_repository.png` | Your repository URL, uploaded application/configuration files, and branch selector | 1 |
| [ ] | `E02_git_history.png` | `git branch -a` and `git log --oneline --graph --all --decorate`; four substantive commits and feature merge | 1 |
| [ ] | `E03_actions_success.png` | Successful GitHub Actions run for the submitted commit; checkout, Python, dependencies, tests, Docker build and smoke-test steps | 2 |
| [ ] | `E04_pytest.png` | Actual pytest command, identifiable CRUD tests, and passing summary | 3 |
| [ ] | `E05_docker_build.png` | Completed image build and image tag/ID | 4 |
| [ ] | `E06_docker_runtime.png` | Running/healthy Compose service, localhost port mapping, and the attached Terraform-managed volume/network | 4, 7 |
| [ ] | `E07a_terraform_init.png` | Successful `terraform init` and selected provider | 5 |
| [ ] | `E07b_terraform_validate.png` | Successful `terraform validate` on your machine | 5 |
| [ ] | `E08a_terraform_plan.png` | Plan for two infrastructure resources on a fresh deployment | 5 |
| [ ] | `E08b_terraform_apply.png` | Successful apply creating the network and volume | 5 |
| [ ] | `E09_terraform_output.png` | Actual network name, volume name and application URL outputs | 5 |
| [ ] | `E10_ansible_first_run.png` | Successful first playbook recap; dependency/environment tasks visible | 6 |
| [ ] | `E11_ansible_second_run.png` | Immediate repeat with unchanged inputs: `changed=0`, `failed=0`, `unreachable=0` | 6 |
| [ ] | `E12a_browser_add.png` | Browser URL and successful creation of a test student | 7 |
| [ ] | `E12b_browser_view.png` | Directory showing the inserted student details | 7 |
| [ ] | `E12c_browser_update.png` | The same student with a changed course, semester, or name | 7 |
| [ ] | `E12d_browser_delete.png` | Successful deletion and disappearance of the test record | 7 |
| [ ] | `E13a_release_before.png` | Initial visible application version and a student retained for the upgrade demonstration | 7 |
| [ ] | `E13b_release_after.png` | Updated code/version, successful rebuild/redeployment, and new visible version | 7 |
| [ ] | `E14_persistent_student.png` | The pre-upgrade student still present after container replacement | 4, 7 |
| [ ] | `E15_terraform_destroy.png` | Successful destroy after stopping Compose, showing resource cleanup | 5 |

A Terraform URL output is configuration, not a health check. Verify browser access after Compose starts. A green pytest job alone is also insufficient for `E03`; the image-build step must succeed.

## 4. Final demonstration order

1. Show the repository, branches and commit graph.
2. Show the successful hosted workflow and local tests.
3. Show Terraform init, validate, plan, apply and output.
4. Run Ansible twice with the same inputs and explain the second recap.
5. Build/start with Compose and inspect the healthy application, port and volume.
6. Perform add, view, update and delete through the browser.
7. Leave another test student in the database; update the application version/code, rebuild and redeploy; verify the updated version and retained record.
8. Collect screenshots before cleanup. Stop Compose, then demonstrate `terraform destroy`. This removes the managed database volume and its student data. Reapply/configure/deploy again if you need the application running for a later presentation.

## 5. Final package check

- [ ] Application source, templates, local Bootstrap/CSS, and dependencies are included.
- [ ] `.github/workflows/ci.yml`, tests, Dockerfile, Compose file and `.dockerignore` are included.
- [ ] All four Terraform source/configuration files and `.terraform.lock.hcl` are included.
- [ ] Ansible inventory, playbook, variables and template are included.
- [ ] The report covers all seven tasks, actual results, expected outputs, and remaining limitations accurately.
- [ ] Your local `.env`, signing secret, virtual environments, Terraform state/plan files and live student database are excluded from Git and the submission source archive.
- [ ] Your final GitHub commit and submitted source match.
- [ ] Submission is completed by 13 December 2026.
