# Project Testing Report

**Project:** AI-Powered Personalised Career Guidance and Skill Gap Analysis Platform  
**Execution date:** 2026-12-05  
**Overall status:** Core automated and targeted live-stack checks PASS. External speech, provider, load, accessibility, and production deployment audits remain unverified. No deployment performed.

## Environment

- Windows 11, Python 3.15, Java 24, Maven 3.10, Node/npm; React 19/Vite 7 and Spring Boot 3.5.5.
- Tests use local O*NET/ESCO files; account integration tests use isolated H2 with test migrations.
- Final runtime: Docker frontend/backend/MySQL healthy at 8081/8091; MySQL 8.4. Flyway V9 applied after user approval. No external deployment.
- Secret values were not printed or included in this report.

## Execution summary

| Check | Command / method | Expected | Actual | Status |
|---|---|---|---|---|
| Python | `venv\Scripts\python.exe -m pytest` | Matcher, preprocessing, resources and smoke tests pass | 87 passed; exit 0 | PASS |
| Backend | `mvn -B -f backend/pom.xml clean package` | Spring API, auth, owner scoping, tools and services pass | 38 tests; 0 failures/errors/skips; JAR packaged | PASS |
| Frontend | `npm test -- --run` in `frontend/` | Component and utility tests pass | 7 files, 42 tests; exit 0 | PASS |
| Production build | `npm run build` in `frontend/` | Vite build completes | 68 modules transformed; exit 0 | PASS |
| Resume edge tests | Included in backend suite; synthetic PDF bytes only | Valid text PDF parsed; empty, malformed, encrypted and over-15-page inputs rejected safely | 5/5 passed | PASS |
| API smoke | Temporary guest backend, auth off, AI/Adzuna credentials blank; prior recorded run | Health/catalog/match and invalid request behavior | Health HTTP 200; skills HTTP 200 (68); valid match returned 3 roles; invalid rating HTTP 400 | PASS |
| Roadmap regression | H2-backed `AuthFlowTest`, Vitest pages/dashboard | Canonical generation, task completion, user scoping, imported progress preservation | Assertions pass, including legacy PUT HTTP 405 and no-overwrite import | PASS |
| Skill evidence passport | H2 API owner-scope test and Vitest skill-gap page test | Add evidence to selected skill; include it in report; other user cannot delete; owner can delete | API and UI component assertions pass against the H2 test schema; Flyway V8 itself was not executed | PASS (H2/mock only) |
| Unified job workflow | Applications page component test and route source check | Keep job comparison and saved history accessible from Applications | Mocked UI flow passes; browser navigation not run | PASS (component) |
| Browser E2E | `npm run test:e2e` in `frontend/` | Complete authenticated journey in real browser | 1 Playwright journey passed in 12.7 seconds; temporary-account cleanup verified | PASS |
| MySQL/Flyway | V8/V9 migrations and live API validation | Confirm real schema, migration, and persistence | Flyway V9 applied; pre-existing record counts unchanged; feedback API 200; temporary accounts removed | PASS |
| npm audit | `npm audit --audit-level=high` in `frontend/` | No high-severity dependency advisories | 0 vulnerabilities after dependency updates | PASS |
| OWASP Dependency-Check | CI command `org.owasp:dependency-check-maven:13.0.0:check -DfailBuildOnCVSS=7` | Dependency vulnerability report | Attempted on 2026-12-05. NVD rejected the empty API key and the scanner had no local CVE documents, so analysis stopped before reporting dependencies. Do not paste a key into chat; set `NVD_API_KEY` in the local shell and rerun. | BLOCKED |
| Live AI/Adzuna | Real provider credentials/network | Success, invalid-key, timeout and provider error behavior | Not called; unit coverage verifies local AI fallback only | NOT TESTED |
| Voice/browser | Microphone and speech provider | Permission, transcript and submit behavior | Browser speech APIs and a simulated microphone were available; physical microphone and transcription service were not tested | PARTIAL |
| Performance | Eight concurrent valid `POST /api/matches` requests using the previously validated assessment profile | Observe recommendation responses and configured overload handling | 4 HTTP 200 responses with 10 recommendations each (mean 2,370 ms; max 2,397 ms); 4 HTTP 503 responses from the four-slot guard. No formal acceptance target or longer load profile was supplied. | PARTIAL |
| Accessibility | axe-core 4.10.3 scan of live `/login` | Detect automated accessibility rule violations | 24 rules passed, 0 violations, 1 incomplete rule. Authenticated screens and manual keyboard, contrast, screen-reader checks were not included. | PARTIAL |
| Security | npm audit and OWASP Dependency-Check | Report known dependency risks | Frontend npm audit: 0 vulnerabilities. OWASP scan attempted but blocked by missing NVD API key before dependency analysis. This is not a full security or penetration test. | PARTIAL |

### Totals

- **Automated tests executed:** 167 (38 Maven + 42 Vitest + 87 pytest); **167 passed, 0 failed**.
- The isolated resume tests are included in the 35 Maven total, not counted twice.
- Live API smoke checks above are request checks and are not included in the 161 test-case count.
- Playwright E2E is reported separately: 1 passed.

## Coverage and issues

- Deterministic unit/component and H2-backed API tests cover matching, input limits, authentication, refresh behavior, user ownership, assessment persistence, roadmap generation/progress, skill tools, and fallback behavior.
- BUG-001, the conflicting legacy array/canonical roadmap contract, is fixed and covered. See `ISSUE_REPORT.md` and `BUG_FIX_LOG.md`.
- The approved refinements add an account-scoped Skill Evidence Passport and move job-fit analysis/history into Applications. Existing `/api/me/job-descriptions` endpoints and records remain intact; `/job-matcher` redirects to `/applications`.
- Verification caught an evidence read-path defect after inserts succeeded. The query now maps/group rows explicitly; H2 integration verifies persistence, response inclusion, and ownership.
- Five new synthetic-PDF tests cover valid extraction and safe rejection of no-text, malformed, encrypted, and too-many-page PDFs. A synthetic PDF was analyzed and saved through the authenticated MySQL flow; no personal resume was used.
- V8 creates `skill_evidence`; V9 adds `CAREER_FUSION` to the allowed career-tool record types. Both are present in live Flyway history; V9 preserves prior records and their counts were verified.
- BUG-001 to BUG-004 and the auth refresh race have targeted fixes and verification. Remaining limits are physical speech service, valid Jooble provider key, and formal load/security/accessibility audits.

### Live follow-up testing — 2026-12-05

- Docker frontend, backend, and MySQL were healthy during the follow-up checks.
- Authenticated temporary-account flows returned HTTP 200 for profile update, recommendations (3 roles), assessment save, target-role save, skill-gap retrieval (63 skills), interview start (5 questions) and answer submission, and synthetic PDF resume analysis. Temporary accounts were deleted through the app API.
- Before the approved V9 migration, feedback persistence returned HTTP 500 because MySQL rejected `CAREER_FUSION`. After V9, live feedback returned HTTP 200 and saved its reward counts; existing rows were preserved.
- Live job search returned 10 Remotive fallback listings. Jooble rejected the configured key; this does not count as successful Jooble integration.
- Chromium exposed speech APIs and a simulated microphone was acquired, but physical microphone/transcription testing remains NOT TESTED.
- Eight concurrent valid match calls yielded 4 HTTP 200 and 4 guarded HTTP 503. No performance acceptance threshold was defined.
- See `FINAL_EXECUTION_REPORT_2026-12-05.md` for detailed per-check results and current issue root causes; it supersedes the earlier statements below for live MySQL, jobs, voice API availability and performance observations.

### Bug fixes and retest — 2026-12-05

- Updated React Router and `ws`; npm audit returned **0 vulnerabilities**. Vitest now passes **42 tests across 7 files**, and the frontend build passes.
- Production profile disables SpringDoc/Swagger; dedicated profile test confirms docs return 404.
- Added same-scope auth refresh coalescing and a focused unit test. The updated authenticated Playwright journey passes **1/1**, with cleanup verified (zero QA-prefixed accounts remain).
- Applied V9 after explicit approval to permit `CAREER_FUSION` records. Flyway is at V9; prior record counts are unchanged. Maven clean package passes **38/38**.

## Important warnings and limitations

- Maven emitted a non-fatal Flyway community metadata HTTP 401 warning and Java/Mockito agent warnings; the test build completed successfully.
- The earlier short API benchmark used four requests per run; it is a smoke timing sample, not load evidence.
- No production security audit, real physical-microphone test, or deployment was performed. Authenticated browser flow, MySQL migration, and a live external fallback provider request were tested as stated above.
- Security and deployment readiness are **NOT VERIFIED**. Do not describe this project as production secure or completely tested.

## Files modified in this testing task

- New test: `backend/src/test/java/edu/careerguidance/service/ResumeAnalyzerServiceTest.java`.
- Approved feature changes include `CareerIntelligenceController.java`, `CareerIntelligenceRepository.java`, `V8__create_skill_evidence.sql`, `AuthFlowTest.java`, `V1__auth_flow_schema.sql`, `SkillGapPage.jsx`, `SkillGapPage.test.jsx`, `CareerToolsPages.jsx`, `CareerToolsPages.test.jsx`, `App.jsx`, `WorkspacePage.jsx`, `CareerCockpitLayout.jsx`, and `cockpit.css`.
- Testing documentation: all six files under `docs/testing/`.
- Earlier BUG-001 implementation changes are listed in `BUG_FIX_LOG.md`; unrelated pre-existing dirty files were preserved.
