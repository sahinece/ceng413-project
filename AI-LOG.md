# AI Use Log - Group 20

AI tool: Claude (claude.ai), used by Ece Şahin and Irmak Büyükkaya.

Rule we followed: AI-written code went through the same quality gate as our own code (ruff, pytest + coverage, bandit, detect-secrets, pip-audit, Docker rules). No secrets were pasted into the AI chat.

## Ece Şahin-Nilsu Aygül 

### 1. Choosing the language and project plan (14 Dec 2026)
- Checked: Compared it with the course rules and the team's skills.
- AI mistake: AI started a full version in Go without asking. Our team does not know Go, so I rejected it and we restarted in Python/Flask, step by step.

### 2. Setup: Python, .venv, Git, GitHub repo (14 Dec 2026)
- Checked: Ran `python --version` and `git config --list`, pushed a first commit.
- AI mistake: No clear mistake. PowerShell blocked the venv script; AI gave the `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` fix.

### 3. app.py, models.py, project and epic pages, FR-01 to FR-04 (14 Dec 2026)
- Checked: Created, edited and archived a project in the browser.
- AI mistake: A template called `projects.edit_project` before the function existed (BuildError). AI gave the missing function.

### 4. Dockerfile: multi-stage, non-root user, pinned base image (15 Dec 2026)
- Checked: VibeHub release pipeline.
- AI mistake: The first build was blocked by the image scan (9 HIGH, 28 MEDIUM in OpenSSL and zstd) because AI's base image was not updated. We added `apt-get upgrade` and the next scan had 0 findings.

### 5. Deploy on VibeHub with PostgreSQL (15 Dec 2026)
- Checked: Opened the live URL and read the pod log.
- AI mistake: The site gave 502 and readiness stayed 0/1. AI had not added the `/readyz` endpoint that VibeHub checks. We added `/readyz` with a database check and an access log; readiness became 1/1.

### 6. Requirement pages: create, edit, delete, filter, detail, FR-05 to FR-08 (15 Dec 2026)
- Checked: Browser and 7 new unit tests in `tests/test_requirements.py`.
- AI mistake: A paste left duplicate imports in `requirements.py`; ruff found them. AI gave the full clean file.

### 7. Sprint pages and live board, FR-14 to FR-17 and FR-21 to FR-23 (15 Dec 2026)
- Checked: Failed one step in the browser and the board changed without F5. 5 new unit tests in `tests/test_sprints.py`.
- AI mistake: No clear mistake.

### 8. pipeline.sh and GitHub Actions CI (15 Dec 2026)
- Checked: `bash pipeline.sh` showed QUALITY GATE: PASSED with 91% coverage. The CI run was green.
- AI mistake: Lint failed at first because AI used `except Exception` (ruff BLE001) and `timezone.utc` (ruff UP017). We changed them to `SQLAlchemyError` and `datetime.UTC`.

### 9. README and the team's demo study guide (15-16 Dec 2026)
- Checked: Compared them with the real code and test results.
- AI mistake: AI wrote the first drafts. We checked the numbers (39 tests, 91% coverage) against our own runs.
### 10. New design: sidebar, team panel, stat cards, project cards, state badges (16 Dec 2026)
- Checked: Looked at every page locally, ran `bash pipeline.sh` (QUALITY GATE: PASSED), then checked the live site after deploy.
- AI mistake: The first card width (170px) was too wide, so the sixth stat card wrapped to a new line. We changed it to 140px.

### 11. Image scan blocked the release again (16 Dec 2026)
- Checked: Read the image-scan log on VibeHub. 109 findings had no published fix and did not block, but 2 HIGH findings (passwd and login.defs, CVE-2026-150246) had a fix.
- AI mistake: The Dockerfile already had `apt-get upgrade`, but the build reused the cached layer from the day before, so the new fix was not installed. Changing the command to `apt-get full-upgrade` forced a fresh run; the next scan passed and the release was deployed.

## Irmak Büyükkaya-Ece Dedebal

All on 14 Dec 2026.

### 1. Setup: Python 3.14, Git settings, clone, .venv
- Checked: Checked the versions and git settings in the terminal.
- AI mistake: AI first gave Windows/PowerShell commands, but I use a Mac. After it saw my screenshot it switched to Mac commands.

### 2. status.py: calc_test_status and calc_requirement_status + unit tests (FR-19/20)
- Checked: Ran pytest, 10 tests passed.
- AI mistake: The first code had unnecessary docstring lines. I asked AI to remove them.

### 3. status.py: latest_test_status and requirement_status helpers + tests
- Checked: Ran pytest, 14 tests passed. The tests use fake objects (SimpleNamespace) instead of a real database.
- AI mistake: No clear mistake.

### 4. Create test case page (FR-09/10)
- Checked: Filled the form in the browser and saw `POST 302` in the terminal.
- AI mistake: No clear mistake. On Mac, port 5000 belongs to AirPlay, so AI suggested port 5001.

### 5. Test case list and detail pages
- Checked: Opened both pages and checked the steps and status.
- AI mistake: No clear mistake.

### 6. Edit test case: add, remove and reorder steps, link requirements (FR-11/12)
- Checked: Reordered steps, added a new step and checked the detail page.
- AI mistake: No clear mistake.

### 7. Copy test case (FR-13)
- Checked: Copied a test and saw "Copy of ..." with the same steps.
- AI mistake: AI did not explain clearly where to add the code, so it gave the full file. It also said the button was on line 6, but it was on line 7; I noticed and fixed it.

### 8. Run test screen (FR-18)
- Checked: Setting one step to failed made the status "failed". Setting all steps to passed made it "passed".
- AI mistake: No clear mistake.

### 9. Run history (FR-24)
- Checked: The detail page listed 3 runs with the newest on top.
- AI mistake: No clear mistake. We noted that times are in UTC (3 hours behind Turkey).

### 10. Page tests: 7 tests with the Flask test client
- Checked: Ran pytest, 21 tests passed in total. Also ran ruff.
- AI mistake: AI added unnecessary `# noqa: E402` comments. Ruff reported them (RUF100); we fixed them with `ruff check --fix` and ran the tests again.

## What we learned

- AI code is not correct just because it runs. Ruff, the image scan and the readiness probe each caught a real AI mistake.
- AI does not know our environment (Mac vs Windows, the VibeHub rules) unless we tell it or show a screenshot.
- We always ran the tests ourselves after each AI change.