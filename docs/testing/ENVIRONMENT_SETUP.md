# Test Environment Setup and Prerequisites

## Automated local suites

Run from the repository root in PowerShell:

```powershell
venv\Scripts\python.exe -m pytest
mvn -B -f backend/pom.xml test
Set-Location frontend
npm ci
npm test -- --run
npm run build
```

The backend suite needs Java 24, Maven and cached/downloadable Maven dependencies. Python tests need the project virtual environment and project dependencies. Frontend checks need Node/npm and the lockfile dependencies.

## Full authenticated app / browser E2E

The Playwright test requires:

- Docker Desktop/Engine running and `docker compose ps` working.
- Locally generated `data/processed/` files used by the matcher.
- A dedicated disposable test database; never point browser tests at a database containing real user data.
- A private local `.env` copied from `.env.example`, with matching MySQL credentials and a private JWT secret. Do not commit `.env` or paste secret values into logs/reports.
- `AUTH_ENABLED=true` and `VITE_AUTH_ENABLED=true` for the authenticated journey.
- Chromium installed: `cd frontend; npx playwright install chromium`.

Then start the isolated stack and run the browser suite:

```powershell
docker compose up -d --build
Set-Location frontend
$env:PLAYWRIGHT_BASE_URL = 'http://127.0.0.1:8081'
npm run test:e2e
```

Afterwards inspect the test data and stop containers using the project instructions. Do **not** run `docker compose down -v` if the configured volume may contain data you need; that option deletes volumes.

In this QA run Docker Engine was unavailable, no MySQL/UI/API listener was active, and Playwright's expected browser-cache `.links` path returned `ENOENT`. The E2E workflow therefore remains BLOCKED.

## Configuration names

Values belong in a private environment, never in frontend code or this report. Names documented in `.env.example` include:

- Database: `MYSQL_ROOT_PASSWORD`, `DATABASE_URL`, `DATABASE_USERNAME`, `DATABASE_PASSWORD` (Python loader also recognizes `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`).
- Authentication: `AUTH_ENABLED`, `JWT_SECRET`, `AUTH_ACCESS_TOKEN_SECONDS`, `AUTH_REFRESH_TOKEN_DAYS`, `AUTH_COOKIE_SECURE`, `VITE_AUTH_ENABLED`.
- Admin seed (optional): `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `ADMIN_NAME`.
- Optional AI: `CAREER_AI_API_KEY`, `CAREER_AI_BASE_URL`, `CAREER_AI_MODEL`.
- Optional live jobs: `JOOBLE_API_KEY`, `JOOBLE_DEFAULT_LOCATION`; optional Adzuna fallback: `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`, `ADZUNA_COUNTRY`. Remotive is a no-key, remote-only last resort; its public feed may be delayed by 24 hours.
- Local data / API: `PROCESSED_DATA_DIR`, `PROJECT_ROOT`, `PYTHON_EXECUTABLE`, `SERVER_PORT`, `CORS_ORIGINS`, `MATCH_MAX_BODY_BYTES`, `ASSESSMENT_MAX_BODY_BYTES`, `IMPORT_MAX_BODY_BYTES`, and rate/concurrency settings.

Blank AI and job-provider credentials are supported. Remotive is attempted as a remote-only last resort; Jooble and Adzuna require valid provider credentials. Live provider responses were not tested. Authentication-enabled startup runs Flyway; test evidence here is H2-backed and does not establish real MySQL migration readiness.

The approved Skill Evidence Passport adds Flyway migration `V8__create_skill_evidence.sql`. It creates a new user-owned evidence table and index; it does not rewrite or delete existing tables/rows. To apply it to your local configured database and rebuild the UI, run from the project root:

```powershell
docker compose up -d --build backend frontend
docker compose ps
docker compose logs --tail 100 backend
```

V8 has been exercised only with the isolated H2 test schema, not a real MySQL instance. Existing job-description records remain in `career_tool_records` and continue using the same API after their UI moves into Applications.

## External checks

- `npm audit --audit-level=high` requires network/DNS access to `registry.npmjs.org`; current run was blocked by `ENOTFOUND`.
- CI's `org.owasp:dependency-check-maven:13.0.0:check` requires NVD feed access; optionally provide `NVD_API_KEY` securely in CI.
- Live OpenAI/Jooble/Adzuna checks need authorized test credentials and synthetic input. Never submit real user resumes or profile data for this test.
- Voice tests need a supported browser, microphone permission and reachable browser speech service. Perform them manually and record browser/OS/permission state.

## Manual workflow checklist

Once the isolated stack is running, manually verify registration/login, profile save/reload, assessment, role selection, skill-gap status, roadmap generation/completion, synthetic resume upload, project status, mentor/interview, job search/application tracking, dashboard refresh, logout/relogin and admin authorization. Use two synthetic accounts to check data isolation. Record actual observations; do not mark unchecked items as PASS.
