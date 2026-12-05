# Bug Fix Log

## BUG-001 — Roadmap contract conflict

- **Root cause:** The legacy array-based `PUT /api/me/roadmap` stored data separately from the canonical multi-phase roadmap returned by GET/generation/progress routes.
- **Changes made:**
  - `backend/src/main/java/edu/careerguidance/auth/AccountDataController.java` — removed the obsolete array PUT contract; local data import merges legacy progress.
  - `backend/src/main/java/edu/careerguidance/auth/AccountDataRepository.java` — imports insert missing keys only; removed delete-and-reinsert behavior.
  - `backend/src/main/java/edu/careerguidance/auth/CareerToolsController.java` — canonical roadmap responses include owner-scoped legacy progress.
  - `frontend/src/pages/WorkspacePage.jsx` — removed old array API consumers.
  - `frontend/src/pages/RoadmapPage.jsx` — displays preserved legacy checklist history alongside the canonical plan.
  - `backend/src/test/java/edu/careerguidance/auth/AuthFlowTest.java`, `frontend/src/pages/RoadmapPage.test.jsx`, `frontend/src/pages/CareerDashboard.test.jsx` — regression coverage.
- **Data safety:** No database migration; no records deleted or overwritten. Import is insert-if-absent. Existing array PUT clients now receive 405.
- **Retest:** Backend canonical roadmap, completion and owner/import assertions pass; frontend roadmap and dashboard tests pass. Full suites: Maven 35/35, Vitest 39/39, pytest 87/87.
- **Status:** **PASS — resolved in isolated tests.** Live MySQL and browser verification remain NOT TESTED.

## Resume analyzer test coverage

- **Change:** Added `backend/src/test/java/edu/careerguidance/service/ResumeAnalyzerServiceTest.java` using generated synthetic PDFs only.
- **Cases:** Valid text extraction, PDF with no selectable text, malformed bytes, encrypted PDF, and 16-page PDF over the 15-page limit.
- **Result:** 5/5 passed in targeted run and included in the full Maven run.
- **Product-code fix:** None was needed; all tested inputs returned expected bounded results or controlled 422 errors.

## Approved feature refinements (2026-12-05)

- **Skill Evidence Passport:** Added account-owned evidence for Project, Certification, Course, Work sample, or Experience, linked to a skill in the selected target role. The API validates the selected role and canonical skill name, returns evidence with the skill-gap report, and restricts deletion to the record owner.
- **Schema safety:** `V8__create_skill_evidence.sql` adds only a table and index. No existing career records are deleted or rewritten. The migration has not yet been verified against live MySQL.
- **Job workflow simplification:** Moved job description comparison, results, and history inside Applications. Existing `/api/me/job-descriptions` API/storage stays intact, and `/job-matcher` forwards to `/applications`.
- **Root cause found during feature verification:** Evidence inserts persisted, but report reads returned empty evidence. Replaced the callback read with explicit mapped rows and grouping. The H2 ownership test now passes.
- **Files changed:** `backend/src/main/java/edu/careerguidance/auth/CareerIntelligenceController.java`, `CareerIntelligenceRepository.java`, `backend/src/main/resources/db/migration/V8__create_skill_evidence.sql`, `backend/src/test/java/edu/careerguidance/auth/AuthFlowTest.java`, `backend/src/test/resources/db/migration-h2/V1__auth_flow_schema.sql`, `frontend/src/pages/SkillGapPage.jsx`, `SkillGapPage.test.jsx`, `CareerToolsPages.jsx`, `CareerToolsPages.test.jsx`, `frontend/src/App.jsx`, `WorkspacePage.jsx`, `components/CareerCockpitLayout.jsx`, and `cockpit.css`.
- **Verification:** Maven 36/36, Vitest 41/41, pytest 87/87, Vite production build PASS. Real MySQL migration, browser E2E, and live external providers remain NOT TESTED.

No other reproducible bug was fixed in this pass. Dirty files predating this QA task were preserved.
