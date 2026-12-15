# Project Tracker: CENG413 Term Project (Group 20)

A web app that tracks **requirements, sprints and tests**.

- A **manager** creates projects, epics and sprints.
- A **business analyst** writes requirements with acceptance criteria.
- A **QA analyst** writes test cases with ordered steps, runs them and records a result for every step.

When QA saves a result, the requirement and the sprint board change **at once**:

```
epic → requirement → test case → step → result → live status
```

**Live site:** https://ceng413-grup-20-project-tracker.okan-uni.atptech.services

## Team

| Member | Built | Presents in the demo |
|---|---|---|
| Ece Şahin (lead) | Project skeleton and database tables; projects and epics; requirements; sprints and live board; Dockerfile; VibeHub deploy; pipeline.sh and GitHub Actions; tests for these parts | **Platform and projects:** `app.py`, `/healthz` and `/readyz`, Dockerfile, quality gate, VibeHub deploy; projects and epics page |
| Irmak Büyükkaya | Test cases, test runs and run history; status rules (`status.py`) and their unit tests; tests for the test case pages | **Test cases and runs:** writing a test case with steps, copying, running a test, run history |
| Nilsu Aygül | AI use log (`AI-LOG.md`); written demo script | **Requirements and status rules:** adding and filtering requirements; how a test result becomes a requirement status (`status.py`) |
| Ece Dedebal | Exploratory testing of the live site and test report (`docs/test-report.md`); user guide in this README | **Database and sprint board:** the tables and their links (`models.py`); sprints and the live board |

## Status rules

| If… | …then |
|---|---|
| any step of a test failed | the test failed |
| all steps passed | the test passed |
| all tests of a requirement passed | requirement: **verified** |
| any test of a requirement failed | requirement: **failed** |
| some tests have not run yet | requirement: **waiting** |

The rules are in `status.py` and tested in `tests/test_status.py`.

## Run it on your computer (Windows)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
flask --app app run --debug
```

Open http://127.0.0.1:5000. Without `DATABASE_URL`, the app uses a local SQLite file (`instance/local.db`).

## Tests and quality gate

```bash
python -m pytest              # 39 tests, about 91% coverage
bash pipeline.sh              # in Git Bash: lint, test, sast, secrets, deps, docker
```

| Stage | Tool | Question |
|---|---|---|
| lint | ruff | Is the code clean? |
| test | pytest + pytest-cov (gate: 80%) | Do the tests pass? Is enough code tested? |
| sast | bandit | Are there risky patterns in the code? |
| secrets | detect-secrets | Did a key or password get into Git? |
| deps | pip-audit | Do our libraries have known vulnerabilities? |
| docker | two rules | Pinned base image? Non-root user? |

The same gate runs on **GitHub Actions** for every push (`.github/workflows/ci.yml`).

## Deploy (VibeHub)

1. Push to `main` on GitHub.
2. VibeHub: **Start release**. VibeHub runs its own pipeline: git-clone, secret scan, SAST, SCA, build, image scan, SBOM and build gate.
3. When the build is green: **Deploy**.

- The database is a VibeHub **PostgreSQL component** linked to the web service. VibeHub gives the app `DATABASE_URL`; there is no password in the code.
- `/healthz` (liveness) always answers `ok`.
- `/readyz` (readiness) checks the database and answers `ready`, or `503` when the database is not reachable.

### Problems we met while deploying

| Problem | Cause | Fix |
|---|---|---|
| First build blocked by the image scan: 9 HIGH, 28 MEDIUM | Old OpenSSL and zstd packages in the `python:3.12-slim` base image | `apt-get upgrade` in the Dockerfile; the next build had 0 findings |
| Site answered 502 although the app was running | The platform asks `/readyz` whether the app is ready; we only had `/healthz` | Added `/readyz`, which also checks the database |

## Configuration

| Variable | Meaning |
|---|---|
| `DATABASE_URL` | PostgreSQL address, set by VibeHub. Empty means the local SQLite file. |

## Code map

```
app.py              the Flask app, database setup, /healthz and /readyz
models.py           all tables (Project, Epic, Requirement, TestCase, TestStep, Sprint, TestRun, StepResult)
status.py           the status rules
pages/              one file per part: projects, requirements, testcases, sprints
templates/          the HTML pages, one folder per part
tests/              pytest tests (conftest.py sets up an in-memory database)
Dockerfile          multi-stage build, python:3.12-slim, non-root user, HEALTHCHECK
pipeline.sh         the local quality gate (same stages as the Week 8 lab)
```

## Engineering rules from the course

| Rule | Where |
|---|---|
| Stateless app, data in a VibeHub database | PostgreSQL component, `DATABASE_URL` |
| Non-root user, pinned base image | `Dockerfile` (`USER appuser`, `python:3.12-slim`) |
| Keys and settings from environment variables | `DATABASE_URL`; the secrets stage checks this |
| Health endpoint and resource limits | `/healthz`, `/readyz`; pod limits on VibeHub |
| Unit tests and a pipeline with a security check | `tests/`, `pipeline.sh`, GitHub Actions |
| README and an AI use log | this file, `AI-LOG.md` |