# Final Test Execution Report — 2026-12-05

## Scope and environment

- Project: AI-Powered Personalised Career Guidance and Skill Gap Analysis Platform.
- Windows 11, PowerShell, Java 24, Maven 3.10.0, Python 3.15 / pytest 9.1.1, Node/Vite/Vitest, Docker Desktop.
- Services after rebuild: frontend `127.0.0.1:8081`, backend `127.0.0.1:8091`, MySQL 8.4.
- Testing only; no external deployment. The database volume was kept. Temporary QA accounts were deleted through the app API and verified absent.

## Execution summary

| ID | Area / scenario | Expected | Actual result | Status |
|---|---|---|---|---|
| PY-01 | Python unit/data pipeline tests | All tests pass | 87 passed | PASS |
| FE-01 | Vitest component/page tests | All tests pass | 42 passed across 7 files | PASS |
| FE-02 | Frontend production build | Vite creates production bundle | Build succeeded | PASS |
| BE-01 | Clean Maven package and backend suite | Java compiles and tests pass | 50 main and 9 test sources compiled; 38 tests passed; JAR packaged | PASS |
| PY-02 | Python syntax checks | Matcher and VADER helpers compile | `py_compile` succeeded | PASS |
| API-01 | `GET /api/skills` | Nonempty skill list | HTTP 200, 68 skills | PASS |
| API-02 | Valid `POST /api/matches` | Ranked matching results | HTTP 200, 3 results | PASS |
| API-03 | Invalid skill rating | Reject invalid rating | HTTP 400 | PASS |
| API-04 | Guest `POST /api/recommendations` | Return role and explainable fields | Returned a role, `skill_riasec` strategy, and inferred knowledge-graph links | PASS |
| API-05 | `/api/health` and compose health | All services healthy | HTTP 200; frontend, backend, MySQL reported healthy | PASS |
| API-06 | Authenticated profile and career-intelligence integration against MySQL | Profile, assessment, selected role, and skill-gap flows work | Temporary authenticated flow: registration 201; profile update 200; recommendations 200 (3 roles); assessment save 200; target-role save 200; skill gaps 200 (63 skills). Temporary account deleted through app API (200). | PASS |
| API-07 | Interview and resume integration | Interview can start/accept an answer; valid PDF can be analyzed | Interview start 200 (5 questions), text answer 200; generated fictional QA PDF upload 200 (ATS score 53). This score is a synthetic test artifact, not a project result. Temporary account deleted. | PASS (synthetic input) |
| JOB-01 | Authenticated live job search (`software developer`, `Remote`) | Return listings or clear provider/fallback response | HTTP 200; Remotive returned 10 listings. Notice reports Jooble rejected the configured key and Remotive feed may lag up to 24 hours. Temporary account deleted. | PASS WITH LIMITATION |
| AI-01 | Packaged VADER helper, positive/negative English samples | Correctly label supported English text | Positive sample `0.7184`; negative sample `-0.4767` | PASS |
| AUTH-01 | Unauthenticated admin route | Deny access | `/api/admin/status` returned HTTP 401 | PASS |
| SEC-01 | OpenAPI/Swagger access without a session | Disabled or protected in production | Live production backend returned HTTP 404 for both docs paths; unauthenticated admin status remains HTTP 401. | PASS |
| REC-01 | Authenticated recommendation feedback persistence | Authenticated request saves feedback counts | After V9, same-origin authenticated feedback returned HTTP 200 with trial count 1 and positive count 1. Temporary account deletion returned 200. | PASS |
| E2E-01 | Authenticated Playwright career journey | Register, complete profile/assessment, save career, verify persisted saved career | Updated browser journey completed successfully: 1 passed in 12.7 seconds. Temporary-account cleanup returned success; DB QA-prefix count is 0. | PASS |
| DB-01 | MySQL migration and schema-backed operations | V9 applied safely; existing user records retained | Flyway reports V9 success. The five pre-existing categories retain counts: INTERVIEW 11, JOB_DESCRIPTION 1, MENTOR 3, PROJECT 1, ROADMAP 2. Test account count after cleanup: 0. | PASS |
| RES-01 | Resume analyzer unit and live upload | PDF processing and report generation | Five service tests passed; synthetic valid PDF upload returned 200 and report. No personal resume was used. Scanned-image OCR was not tested or verified as implemented. | PASS (synthetic PDF only) |
| VOICE-01 | Browser speech and microphone path | Browser exposes speech APIs and can acquire audio | Chromium exposes speech recognition, speech synthesis, and `getUserMedia`; simulated audio device acquired/stopped successfully. Physical microphone, actual transcription, and Chrome remote recognition were not tested. | PARTIAL |
| PERF-01 | Bounded matching concurrency check | Return valid recommendations up to the configured matcher concurrency and reject excess work gracefully | Eight concurrent valid requests: 4 HTTP 200, each with 10 recommendations (mean 2,370 ms; maximum 2,397 ms); 4 HTTP 503 with the configured busy response. No performance acceptance SLA was supplied. | PARTIAL — guard verified; capacity target absent |
| A11Y-01 | Axe accessibility scan | Identify automated WCAG rule violations on the scanned page | axe-core 4.10.3 scanned the live `/login` page: 24 rules passed, 0 violations, 1 incomplete rule. Authenticated application screens, keyboard-only navigation, contrast review and assistive-technology checks were not covered. | PARTIAL — login page only |
| SEC-02 | OWASP Dependency-Check | Produce a Maven dependency vulnerability report | Ran the CI Dependency-Check 13.0.0 command. It stopped before dependency analysis because `NVD_API_KEY` was unset (NVD client rejected the empty key; no local CVE documents existed). No OWASP finding count/report was produced. | BLOCKED — NVD key required |
| FIX-01 | Feedback record type | Store `CAREER_FUSION` data under schema constraint | Forward-only V9 applied; H2/MySQL feedback tests and live API check pass. | PASS |
| FIX-02 | Production API docs | Hide docs under production profile | SpringDoc disable flags; profile test and live backend both return 404. | PASS |
| FIX-03 | Frontend vulnerabilities | Patched dependency graph | React Router 7.18.7, ws 8.23.1; `npm audit --audit-level=high` reports 0 vulnerabilities. Vitest 42/42 and Vite build pass. | PASS |
| FIX-04 | Auth refresh / browser workflow | Coalesce same-scope refresh; complete authenticated flow | Per-scope refresh sharing unit test passes; authenticated Playwright journey passes. | PASS |

The Maven suite breakdown was: API hardening 6, career catalog 3, match controller 2, what-if 2, auth flow 16, career tools 1, assistant 2, and resume analyzer 5. All had zero failures/errors/skips.

## Issues and root causes

### BUG-001 — High-severity frontend dependency advisories (resolved)

- **Before:** React Router 7.18.4 and `ws` 8.22.0 had high-severity advisories.
- **Fix:** Updated the React Router range and pinned the `ws` override; lockfile resolves React Router 7.18.7 and ws 8.23.1.
- **Verification:** npm audit reports 0 vulnerabilities; Vitest 42/42 and production build pass.
- **Status:** **RESOLVED.**

### BUG-002 — API documentation was publicly reachable (resolved)

- **Expected:** OpenAPI and Swagger UI are disabled or protected in the production profile.
- **Actual:** Unauthenticated requests returned HTTP 200 for `/v3/api-docs` and `/swagger-ui/index.html`. The unauthenticated admin status route correctly returned 401.
- **Root cause:** SpringDoc remains enabled by default; `application-prod.yml` does not disable it, and the authenticated security chain permits requests not under `/api/me/**` or `/api/admin/**`.
- **Affected files:** `backend/src/main/resources/application-prod.yml`, `backend/src/main/java/edu/careerguidance/config/AuthSecurityConfiguration.java`.
- **Fix:** Disabled SpringDoc API docs and Swagger UI in `application-prod.yml`.
- **Impact:** Public API documentation will no longer be available on a production deployment; application API behavior is unaffected.
- **Status:** **RESOLVED.** Profile test and live production-profile Docker backend both return 404.

### BUG-003 — End-to-end test setup and auth refresh race (resolved)

- **Expected:** E2E follows sign-up, assessment, and saved-career flow with authentication enabled.
- **Actual:** The original guest-first test did not match the authenticated app. Repeated refresh calls in React StrictMode development also raced. The test now uses the authenticated workflow, and same-scope refresh calls share one in-flight request.
- **Root cause:** Original test assumed guest access while auth was enabled; development StrictMode could issue duplicate refreshes; repeated retries exhausted the backend registration limiter.
- **Affected files:** `frontend/e2e/career-journey.spec.js`, `frontend/src/api/auth.js`, `frontend/src/api/auth.test.js`.
- **Fix/verification:** Concurrent refresh unit test passes; full Playwright flow completed and passed after the earlier rate-limit window cleared.
- **Status:** **RESOLVED AND VERIFIED.**

### BUG-004 — Feedback insert violated MySQL record-type constraint (resolved)

- **Expected:** A signed-in user can submit `POST /api/me/recommendation-feedback` and persist a strategy reward.
- **Before fix:** Authenticated same-origin request returned HTTP 500 because the MySQL check rejected `record_type='CAREER_FUSION'`.
- **Root cause:** Runtime MySQL constraint excludes the new `CAREER_FUSION` type. H2 tests do not mirror this MySQL constraint, so the Java suite passes while the production-like database fails.
- **Affected modules:** `CareerToolsController`, `CareerFusionBanditService`, `CareerToolsRepository`, and `V9__allow_career_fusion_records.sql`.
- **Fix:** Forward-only V9 altered only the allowed-value check constraint. It preserved all existing rows. Matching H2 schema and a backend feedback-persistence test were added.
- **Verification:** Flyway reached V9; pre-existing counts remained unchanged; live authenticated feedback returned HTTP 200 with the expected updated trial count; temporary test account deleted through app API.
- **Status:** **RESOLVED AND VERIFIED.**

### Resolved during verification — VADER helper missing from Docker image

- The backend Dockerfile originally copied `matcher_cli.py` but not `vader_cli.py`; the container would have returned the graceful “not analyzed” fallback. Added `COPY backend/vader_cli.py /app/backend/vader_cli.py`, rebuilt the backend, and confirmed positive/negative VADER output in the container. This was the only application packaging change made during this test run.

## Deployment readiness and limits

- The tested local stack is healthy and the confirmed issues in this report are resolved. This does not constitute a complete production security, capacity, or deployment certification.
- The local stack was healthy during the API/browser integration checks; the existing MySQL volume remained attached.
- Live MySQL workflows used two uniquely named temporary test accounts, both deleted through the app API. Profile, assessment, target role, skill gaps, interview, and synthetic resume flows returned success.
- Live job search used Remotive fallback (10 listings); Jooble rejected the configured key. This does not confirm successful Jooble integration or guaranteed listing freshness.
- Browser speech APIs and simulated microphone acquisition worked; real microphone speech recognition was not tested.
- A bounded eight-request concurrent matching check was run; four accepted requests returned 10 roles each, and four excess requests received the configured 503 guard response. This is not a formal load/stress test because no acceptance target exists. No deployment was attempted.
- Maven emitted a non-fatal 401 while checking metadata from the Flyway GitHub Packages repository; cached dependencies allowed the clean build and tests to finish successfully.

## Next actions

1. Complete a real interview speech-to-text run in Chrome with the user granting microphone access and speaking an answer; this environment did not test physical speech or the remote recognition service.
2. Validate live Jooble only after receiving an active provider key; the current key was rejected and Remotive fallback returned listings.
3. Rerun Dependency-Check with `NVD_API_KEY` set locally; do not paste the key into chat or commit it.
4. Extend accessibility testing to authenticated screens, keyboard-only navigation, contrast and assistive technology.
5. Define a performance acceptance target and run a longer load profile; the bounded check only verifies the four-slot concurrency guard and observed response behavior.
