# Test Cases and Results

Status uses only executed evidence. Current automated total: 167 tests (38 backend + 42 frontend + 87 Python), all passed.

| ID | Module | Scenario / input | Expected | Actual | Status |
|---|---|---|---|---|---|
| PY-01 | Matching | Ratings, gaps, RIASEC, ordering, top-N and empty profile | Deterministic scores and ranking | Existing matcher tests pass | PASS |
| PY-02 | Data pipeline | Whitespace, empty rows, duplicates, aliases and null values | Normalize safely, preserve identifiers | Pipeline tests pass | PASS |
| PY-03 | Resources/API smoke | Catalog and mocked smoke script | Catalog valid; invalid request rejected | Existing tests pass | PASS |
| BE-01 | API validation | Invalid ratings, body limits, rate limit and health/readiness | 400/413/429/503 or valid response as appropriate | API hardening/controller tests pass | PASS |
| BE-02 | Authentication | Registration, login, CSRF, refresh rotation and logout | Valid session; invalid/replayed session rejected | H2-backed auth tests pass | PASS |
| BE-03 | Authorization/privacy | Admin/user restrictions, owner-scoped records and access | Unauthorized/other-owner data unavailable | H2-backed ownership tests pass | PASS |
| BE-04 | Assessment/profile | Save/retrieve assessment and account profile flows | Owner data persists in isolated test DB | Backend integration assertions pass | PASS |
| BE-05 | Roadmap | Canonical GET, generate, mark complete, reload | Multi-phase object and completion persist | Integration test passes; legacy PUT returns 405 | PASS |
| BE-06 | Legacy progress | Import colliding and new checklist keys | Existing item unchanged; new item visible only to owner | H2 test verifies insert-if-absent behavior | PASS |
| BE-07 | Career tools | Job-description local compare and interview fallback | Structured result without provider key | Unit/controller fallback tests pass | PASS |
| BE-08 | Skill evidence | Save evidence to a selected role skill; reject access by another user; owner can delete | Owner-scoped persistence and report output | H2 integration test passes | PASS |
| PDF-01 | Resume | Synthetic text PDF with contact, skill and section content | Extract fields and bounded ATS heuristic score | Synthetic fixture assertions pass | PASS |
| PDF-02 | Resume validation | Blank/no selectable text PDF | Controlled 422 and helpful error | 422; no-selectable-text message | PASS |
| PDF-03 | Resume validation | Malformed PDF bytes | Controlled 422, no parser stack leak | 422; generic safe message | PASS |
| PDF-04 | Resume validation | Password-protected synthetic PDF | Controlled encrypted/read error | Controlled 422 | PASS |
| PDF-05 | Resume validation | 16-page PDF | Reject over configured 15-page limit | Controlled 422 | PASS |
| FE-01 | Frontend components | Current Vitest suite, including evidence passport and merged job-fit workflow | UI state/events match assertions | 7 files, 42 tests pass | PASS |
| FE-02 | Build | Vite production build | Bundle compiles | 68 modules built | PASS |
| FE-03 | Applications | Open job-fit analysis from Applications; load saved history and submit analysis | History and job-fit report remain available in the unified session | Component test passes; API mocked | PASS |
| FE-04 | Skill gap | Add a project as skill evidence and render returned evidence | Saved evidence appears against the selected skill | Component test passes; API mocked | PASS |
| API-01 | Live guest API | Health and skills catalog | HTTP 200 when service/data ready | Previous isolated smoke: health 200; 68 skills | PASS |
| API-02 | Live matching | Valid profile and invalid rating | Valid matches; invalid input rejected | Previous isolated smoke: 3 matches; invalid rating 400 | PASS |
| E2E-01 | Browser workflow | Register → assessment → save/restore career | Complete authenticated browser flow | Updated Playwright flow passed; temporary account cleanup is included. | PASS |
| DB-01 | MySQL-backed workflow | Read/write profile, assessment, role, skills, feedback, then delete QA account | Data persists; QA data deleted | Profile/intelligence flows passed; feedback returned HTTP 200 after V9; temporary accounts deleted through app API. | PASS |
| DB-02 | Flyway migrations | Apply and verify V8/V9 on real MySQL | Schema migrations apply and existing rows remain | Flyway reports V9; pre-existing career record counts unchanged. | PASS |
| INT-01 | Live job service | Search role and location; receive provider results or fallback | Current results or clear fallback notice | HTTP 200; 10 Remotive fallback listings; Jooble key rejected, which was reported in notice | PASS WITH LIMITATION |
| VOICE-01 | Interview voice | Permissions, speech transcript, empty and valid voice answers | Submit only valid transcript; text still works | Speech APIs available; simulated microphone acquired; physical audio and actual transcription not tested | PARTIAL |
| SEC-01 | Frontend dependency audit | npm advisory scan | No high-severity dependency advisories | `npm audit --audit-level=high` reports 0 vulnerabilities | PASS (frontend only) |
| SEC-02 | OWASP Maven dependency audit | Generate dependency vulnerability report | CI Dependency-Check 13.0.0 was attempted but stopped before analysis: NVD API key unset and no local CVE data; no report/findings produced | BLOCKED — set NVD_API_KEY locally and rerun |
| PERF-01 | Performance | Bounded valid concurrent matching workload | Return recommendations within configured capacity; reject excess requests gracefully | Eight concurrent requests: four HTTP 200 with 10 roles each (mean 2,370 ms; max 2,397 ms), four HTTP 503 from configured four-slot guard; no acceptance target | PARTIAL |
| A11Y-01 | Accessibility | Automated WCAG scan | No rule violations on scanned page | axe-core 4.10.3: login page, 24 passed rules, 0 violations, 1 incomplete; protected screens and manual checks not scanned | PARTIAL — login only |

## Commands executed

```powershell
venv\Scripts\python.exe -m pytest
mvn -B -f backend/pom.xml test
npm test -- --run
npm run build
npm run test:e2e
npm audit --audit-level=high
npx playwright install --list
docker compose ps
```

Latest results on 2026-12-05: Maven 38/38, Vitest 42/42, pytest 87/87, Vite production build passed, and authenticated Playwright passed 1/1. MySQL V9 and live feedback persistence were verified; remaining provider, physical microphone, formal security, accessibility, and capacity checks are labeled NOT TESTED or PARTIAL above.
