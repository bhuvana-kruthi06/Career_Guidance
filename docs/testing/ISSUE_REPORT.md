# Issue and Root-Cause Report

**Status (updated 2026-12-05):** BUG-001 through BUG-004 are fixed and verified. The forward-only MySQL migration was applied after explicit user approval; existing records were preserved. The authenticated Playwright workflow passes. Remaining untested areas are listed in `FINAL_EXECUTION_REPORT_2026-12-05.md`.

## BUG-001 — Roadmap API contract mismatch

- **Expected:** Roadmap clients use the canonical multi-phase object; preserved checklist history remains available and user-scoped.
- **Before fix:** Legacy `PUT /api/me/roadmap` wrote a checklist array to `roadmap_items`, while `GET /api/me/roadmap` returned a multi-phase object from `career_tool_records`. The frontend Workspace consumer also treated that resource as an array.
- **Root cause:** Two incompatible contracts shared one route, and their readers/writers did not agree.
- **Affected areas:** `AccountDataController`, `AccountDataRepository`, `CareerToolsController`, `WorkspacePage`, `RoadmapPage`, roadmap/dashboard tests.
- **Fix:** Retired the obsolete array PUT, retained the multi-phase roadmap contract, exposed existing checklist data as read-only `legacyProgress`, and removed Workspace's account-mode array reads/writes. Local import uses insert-if-absent merging by key.
- **Data impact:** No migration or schema change. No user rows were deleted or overwritten. Legacy progress is preserved and rendered separately; it cannot be edited from the modern roadmap controls.
- **Verification:** Backend tests cover route retirement, generation/completion persistence, owner scoping and import preservation. Frontend tests cover preserved history and dashboard completion summary. Full retest results are in `TESTING_REPORT.md`.
- **Status:** **PASS — resolved in automated tests.** Live MySQL/browser verification remains untested.

## Remaining blockers and coverage gaps

### BUG-004 — MySQL rejected recommendation feedback record type (resolved 2026-12-05)

- **Expected:** Authenticated recommendation feedback persists a strategy reward.
- **Before fix:** Browser-origin request returned HTTP 500. MySQL reported `chk_career_tool_type` rejected `record_type='CAREER_FUSION'`.
- **Root cause:** The live MySQL check constraint does not include the new type. H2's test schema does not reproduce this constraint.
- **Affected areas:** Feedback controller/service/repository and the Flyway migration defining `career_tool_records`.
- **Fix and verification:** Applied forward-only V9 after explicit approval. It changed only the allowed-type constraint. Live feedback returned HTTP 200 with trial count 1; original record counts remained unchanged; temporary account was deleted.
- **Status:** **PASS — resolved in MySQL and tested.**

### Follow-up integration checks (2026-12-05)

- Temporary authenticated account checks for profile, recommendations, assessment, target role, skill gaps, interview and synthetic PDF resume returned success; test accounts were deleted through the app API.
- Live job search returned 10 Remotive fallback listings, while Jooble rejected its configured key. Jooble live access remains unresolved.
- Browser speech APIs and simulated audio capture worked. Real microphone recognition remains untested.
- Updated authenticated Playwright test passed using the current UI/API contract. Initial runs exposed refresh races and test rate limiting; refresh calls are now coalesced per scope.
- Eight concurrent match calls produced 4 HTTP 200 and 4 guarded HTTP 503 responses; no capacity target was defined.

### Fixes in this follow-up

- **BUG-001:** Updated React Router and `ws`; npm audit now reports zero vulnerabilities. Vitest 42/42 and production frontend build pass.
- **BUG-002:** Disabled SpringDoc and Swagger UI under production profile. A dedicated Spring profile test verifies 404 for both paths.
- **Auth refresh race:** Same-scope refresh calls now share one in-flight promise. The focused unit test passes; the authenticated browser journey passes 1/1.
- **BUG-004:** Forward-only V9 was applied with user approval. Matching H2 and live MySQL feedback tests pass; Maven reports 38/38. Existing MySQL records were retained.

## Approved refinements and verification (2026-12-05)

- Added a Skill Evidence Passport with owner-scoped create/read/delete endpoints under `/api/me/skill-gaps/evidence`; evidence is returned in each skill of `/api/me/skill-gaps`.
- V8 adds the `skill_evidence` table and owner/role/skill index; V8/V9 are present in live Flyway history. Migration completion and preservation of existing rows were verified.
- The old job-description analysis form, reports, and saved history now appear inside Applications. Existing job-description API records are preserved; `/job-matcher` redirects to `/applications`.
- A report-read defect found during implementation was fixed. Inserts had succeeded while the skill-gap response omitted evidence; the explicit row-mapped repository query now passes owner-scope API verification.
- Latest results: Maven 38/38, Vitest 42/42, pytest 87/87, Vite production build PASS, Playwright 1/1 PASS, live MySQL migration and feedback PASS.

| ID | Area | Actual evidence / cause | Next step | Status |
|---|---|---|---|---|
| ENV-001 | Docker / app runtime | Docker services were initially unavailable | Stack was subsequently started; frontend, backend and MySQL healthy | RESOLVED |
| ENV-002 | MySQL / Flyway | Live schema was initially unverified | Applied V9; Flyway success and row preservation verified | RESOLVED |
| ENV-003 | Playwright | Initial test mismatch and rate limit | Chromium installed; updated authenticated journey passes 1/1 | RESOLVED |
| ENV-004 | npm audit | Initial registry lookup failed | Reran successfully after network became available; zero vulnerabilities | RESOLVED |
| ENV-005 | OWASP scan | Dependency-Check 13.0.0 was attempted; NVD rejected the empty API key and no local CVE documents existed, so analysis stopped before findings were generated | Set `NVD_API_KEY` privately in the local shell and rerun the scan; do not paste the key into chat | BLOCKED |
| INT-001 | OpenAI / Adzuna | No provider credentials or external requests used; local AI fallback is unit-tested | Use authorized test credentials and synthetic data; exercise bad-key, timeout and provider failures | NOT TESTED |
| UI-001 | Speech and browser compatibility | Browser speech APIs and simulated microphone acquisition work; no physical microphone or actual recognition/transcript was exercised | Complete a real Chrome interview voice test with microphone permission and spoken answer; keep text-answer regression as tested | PARTIAL |
| QA-001 | Performance / accessibility / penetration | Eight valid concurrent matches yielded four HTTP 200 responses with 10 results each (mean 2,370 ms, max 2,397 ms) and four guarded HTTP 503 responses. axe-core login scan: 24 rules passed, 0 violations, 1 incomplete. No performance SLA or penetration test was provided. | Define a load target; audit authenticated screens and manual accessibility; arrange a separate security assessment | PARTIAL |

Live MySQL migration success is verified. Live Jooble is still rejected and Remotive fallback is used. Physical microphone recognition, production security certification, accessibility conformance, formal capacity, and deployment readiness remain unverified.
