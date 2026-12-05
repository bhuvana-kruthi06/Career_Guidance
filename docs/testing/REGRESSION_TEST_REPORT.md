# Regression Test Report

**Date:** 2026-12-05  
**Scope:** BUG-001 roadmap contract fix, skill evidence passport, merged Applications/job-fit experience, and regression suites.

## Roadmap regression

| Behavior | Regression assertion | Result |
|---|---|---|
| Canonical contract | GET/generate/progress return the phase-based roadmap object | PASS — backend H2 integration |
| Progress tracking | Completing a milestone remains completed after reloading the roadmap | PASS — backend H2 integration |
| Dashboard | Completion percent, completed/total values, and next task use canonical data | PASS — frontend component test |
| Legacy contract retirement | `PUT /api/me/roadmap` is no longer accepted | PASS — HTTP 405 assertion |
| Existing checklist preservation | Import collision cannot overwrite old data; absent key is added | PASS — H2 integration assertion |
| Owner isolation | Legacy checklist state is not returned to another account | PASS — H2 integration assertion |
| UI history | Old checklist remains visible after roadmap generation and task completion | PASS — Vitest component test |

## Approved feature refinements

| Behavior | Regression assertion | Result |
|---|---|---|
| Evidence passport | Add evidence to a real target-role skill and render the saved result | PASS — Vitest component test |
| Evidence persistence | Save to database, include in skill-gap response, deny other-user delete, allow owner delete | PASS — H2 integration test |
| Unified job workflow | Job description analysis and saved history are within Applications | PASS — Vitest component test |
| Legacy URL | `/job-matcher` routes to `/applications`; saved analysis API/data remain unchanged | Route source verified; browser navigation NOT TESTED |
| Schema | Additive V8 Flyway migration creates evidence table and owner/role/skill index | Migration reviewed; real MySQL NOT TESTED |

## Full suite after changes

- `mvn -B -f backend/pom.xml test`: **36 passed, 0 failed**. Includes evidence owner scoping and five generated synthetic-PDF cases.
- `npm test -- --run`: **41 passed** across 6 files.
- `venv\Scripts\python.exe -m pytest`: **87 passed**.
- `npm run build`: **PASS**, 68 modules.
- `git diff --check`: **PASS** (line-ending normalization warnings only).

Total automated test executions: **164 passed, 0 failed** (36 Maven + 41 Vitest + 87 pytest). This does not include the incomplete Playwright invocation or request-level smoke probes.

## Regression limitations

Live MySQL (including V8), Docker Compose, complete Playwright user journey, real external providers, microphone behavior, large-scale load, and formal security/accessibility audits were not verified. See `TESTING_REPORT.md` and `ENVIRONMENT_SETUP.md` before claiming readiness.
