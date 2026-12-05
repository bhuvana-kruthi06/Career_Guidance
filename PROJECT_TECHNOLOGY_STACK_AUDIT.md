# Complete Technology Stack, AI Models, External Integrations and Architecture Audit

**Project:** AI-Powered Personalised Career Guidance and Skill Gap Analysis Platform  
**Repository context:** `Career_Guidance`  
**Audit basis:** Current repository source, dependency manifests, migrations and configuration. Runtime status is stated separately; secrets are intentionally not reproduced.

## 1. Frontend Technologies

| Technology | Version in project | Purpose and implementation locations |
|---|---:|---|
| JavaScript / JSX | ES modules; Vite | React application code in `frontend/src/`; bootstrap in `frontend/src/main.jsx`. |
| React / React DOM | 19.3.1 lockfile-resolved | Components, screens and local UI state; `frontend/src/App.jsx`, `frontend/src/pages/`, `frontend/src/components/`. |
| React Router | 7.18.4 | Browser routes and page navigation; `frontend/src/App.jsx`, `frontend/src/components/CareerCockpitLayout.jsx`. |
| Vite + React plugin | 7.3.7 + 5.2.0 resolved | Development server, build and React transformation; `frontend/vite.config.js`, `frontend/package.json`. |
| CSS | Plain CSS, no CSS framework | Responsive themes and design system in `frontend/src/styles.css`, `frontend/src/cockpit.css`, `frontend/src/admin.css`. No Bootstrap, Tailwind or Material UI dependency. |
| State | React hooks and Context | `useState`, `useEffect`, `useMemo`, `useContext`; auth context in `frontend/src/auth/AuthContext.jsx`. No Redux, Zustand or other state package. |
| Browser storage | `localStorage`, `sessionStorage` | Guest profile, preferences, theme, saved careers and draft state via `frontend/src/lib/storage.js` and `frontend/src/hooks/useSessionProfile.js`. Signed-in data is requested from APIs. |
| Charts and icons | Handwritten SVG, HTML and CSS | Progress ring, radar, bar chart, timeline and score badge in `frontend/src/components/ui/Charts.jsx`; custom SVG icons in `frontend/src/components/Icon.jsx`. No charting library. |
| Forms / validation | Native HTML controls; Jakarta Validation on server | Frontend uses input constraints and page-level state; backend records enforce validation annotations. No React Hook Form or Yup/Zod. |
| HTTP communication | Browser `fetch` | Guest APIs via `frontend/src/api/client.js`; account/admin requests via `frontend/src/api/auth.js`. Credentials are included for cookies; bearer access tokens are added for protected APIs. |
| Tests | Vitest 5.0.5; Testing Library 16.3.3 / jest-dom 6.9.1; jsdom 26.1.0 | Unit/component tests under `frontend/src/**/*.test.jsx`. Playwright 1.64.1 is used for browser E2E in `frontend/e2e/` and `frontend/playwright.config.js`. |

UI implementation is component-based but not fully split into a separate `pages` directory for every route: many routes render through `frontend/src/pages/WorkspacePage.jsx`, which composes screens such as profile, assessment, resume, skill gaps and roadmap.

## 2. Backend Technologies

| Technology | Version | Purpose |
|---|---:|---|
| Java | 24 (`maven-compiler-plugin` release and CI setup) | Main API and account/career services. |
| Spring Boot | 3.5.5 | REST application and dependency management; `backend/pom.xml`. |
| Spring MVC / Web | Spring Boot managed | REST controllers and HTTP client. |
| Spring Security | Spring Boot managed | Stateless authentication and role-protected routes; `backend/src/main/java/edu/careerguidance/config/AuthSecurityConfiguration.java`, `GuestSecurityConfiguration.java`. |
| Spring JDBC | Spring Boot managed | Explicit SQL through `JdbcTemplate`; there is no JPA/Hibernate ORM. |
| Jakarta Validation | Spring Boot managed | Request validation annotations in controllers and request records. |
| PDFBox | 3.0.8 | Extract selectable text from uploaded PDF resumes. |
| Springdoc OpenAPI | 2.10.0 | Swagger UI and generated API documentation. |
| Flyway | Spring Boot managed; MySQL module | Versioned database migrations in `backend/src/main/resources/db/migration/`. |
| MySQL Connector/J | Spring Boot managed | JDBC driver for MySQL. |
| Bucket4j | 8.21.0 | Request rate limiting support. |
| Jackson | Spring Boot managed | JSON request/response serialization and matcher subprocess input/output. |

### API endpoints and controllers

- Public matching/catalog: `GET /api/health`, `GET /api/skills`, `POST /api/matches`, `POST /api/recommendations`, `GET /api/careers`, `GET /api/careers/{socCode}`, `GET /api/resources`, `POST /api/what-if`. Controllers: `HealthController`, `MatchController`, `RecommendationController`, `CareerController`, `ResourceController`, `WhatIfController`.
- Authentication: `GET /api/auth/csrf`; `POST /api/auth/register`, `/login`, `/refresh`, `/logout`; `GET /api/me`. Controllers: `AuthController`, `MeController`.
- Account profile: `GET/PUT /api/me/profile`; `GET /api/me/assessments/latest`; `POST /api/me/assessments`; `GET /api/me/recommendations`; `PUT /api/me/target-role`; match-session, saved-career, roadmap and import/delete-account routes. Controller: `AccountDataController`.
- Career intelligence: `POST /api/me/resumes`; `GET /api/me/resumes`, `/resumes/{id}`; `PUT /api/me/resumes/{id}/apply-to-profile`; `GET /api/me/skill-gaps`; `PUT /api/me/skill-gaps/progress`. Controller: `CareerIntelligenceController`.
- Career tools: roadmap, projects, mentor, interview, job-description analysis, applications and summaries under `/api/me/...`, implemented in `CareerToolsController`.
- Admin: `/api/admin/status`, `/overview`, `/records`, `/users`, user detail/status/role/notes/audit routes and content registry API routes, implemented in `AdminController`. Admin page navigation in `frontend/src/pages/AdminConsole.jsx` currently exposes overview, users, profiles, resume analyses, assessments, roadmaps, applications and settings; some backend content registry routes have no corresponding visible navigation page.
- Current source also includes `GET /api/me/jobs/search` in `CareerToolsController` for Adzuna. It is account-protected. Its current Docker runtime is **not updated/verified**: recent logs showed HTTP 404 from the running backend for this route.

### Communication

The browser sends same-origin `/api` requests. Vite proxies requests to the local Spring Boot service during development (`frontend/vite.config.js`). Docker Compose serves the built SPA with Nginx, which proxies `/api/` to the backend (`frontend/nginx.conf`). Spring Boot starts `backend/matcher_cli.py` as a child process and exchanges JSON over standard input/output (`MatcherBridge.java`). The backend connects to MySQL over the Compose network when account mode is enabled.

## 3. Python Technologies, Models and Algorithms

### Python packages

- Local interpreter observed in this workspace: Python 3.15.0. CI also selects Python 3.15. The Dockerfile installs the distribution's `python3` without pinning a minor release.
- **pandas** (`>=2.2.0`) and **NumPy** (`>=2.1.0`): used in data preparation and the career matching engine.
- **openpyxl** (`>=3.1.0`): pandas Excel reader for source workbooks.
- **matplotlib** (`>=3.9.0`) and **seaborn** (`>=0.13.0`): exploratory data visualization in `data_processing/explore_data.py`; not the live frontend charts.
- **mysql-connector-python** (`>=8.4.0`) and **python-dotenv** (`>=1.0.0`): optional database loader support in `backend/load_onet_data.py`.
- **pytest** (`>=8.3.0`): Python tests. `pytest-cov` is declared as a test extra.
- Declared but no application use found in Python source: **plotly**, **Jinja2** (requirements comment calls this future report generation), **tqdm**. These should not be described as active product features.

### Models versus algorithms

**No trained or fitted machine-learning model is present.** There is no training pipeline, saved model artifact, scikit-learn model, embedding model or neural network. The “AI” label does not mean the main matcher is a trained model.

| Algorithm | Input → processing → output | Source and status |
|---|---|---|
| Career match and skill-gap ranking | Skill names with self-ratings 1–5 and optional RIASEC interest codes → map rating linearly to O*NET Level 0–7; calculate importance-weighted skill coverage for every occupation; add capped interest bonus; sort, threshold and return top N roles with gaps. | `data_processing/matching_engine.py` (`CareerMatcher`); invoked through `backend/matcher_cli.py` and Java `MatcherBridge`. Deterministic, local and active when processed O*NET data is present. The score is profile similarity, not hiring probability. |
| Gap priority | Required level minus user level, floored at zero; priority is gap size × O*NET importance. Labels use configured critical/moderate thresholds. | `data_processing/matching_engine.py`. |
| Data cleaning and skill normalization | Read O*NET/ESCO Excel/CSV → trim whitespace, flatten embedded newlines, handle empty/duplicate records, map configured skill aliases, preserve original values and flag uncertain aliases. | `data_processing/clean_data.py`, `normalize_skills.py`, `build_career_skill_map.py`. Batch preprocessing; not a live external API. |
| Career role enrichment | Matcher output + local occupation metadata + profile/assessment → explanatory fit signals, requirements, projects and curated learning links. | `CareerRecommendationService.java`. Rule-based enrichment around the Python matcher. |
| Resume extraction and ATS-style score | PDF bytes → PDFBox text extraction → regular expressions, heading/phrase matching and weighted section completeness/keyword/impact checks → extracted fields, score, missing keywords and suggestions. | `ResumeAnalyzerService.java`. Heuristic rules, not an employer ATS, NLP model or external resume service. Scanned images are not OCR'd. |
| Target-role skill-gap report | Target role requirements + profile ratings + extracted resume skill names + saved progress → compare levels and classify priority. | `CareerIntelligenceController.skillGapReport`. Deterministic rules. |
| Job-description match | User profile/resume keywords and role-gap terms compared with pasted description via lowercased substring checks; `matchPercent = round(coverage × 0.8 + resumeScore × 0.2)`, capped at 100. | `CareerAssistantService.analyzeJobDescription`. Local keyword logic; no external job-description API/LLM. |
| Interview questions and answer feedback | Role/type/gaps generate template questions; local rubric scores detail, STAR-style structure and communication using word/phrase/length heuristics. | `CareerAssistantService.interviewQuestions` and `evaluateAnswer`. Optional LLM feedback may supplement the rubric. Not a validated assessment model. |
| Roadmap and project recommendation | Target role, gap priorities, weekly hours, resume and profile context create deterministic phase/task templates; project catalog filtered by role-family keywords. | `CareerAssistantService.generateRoadmap` and `recommendProjects`; rule/template driven. |

## 4. External Portals, Websites, APIs and Data Sources

| Service/source | URL and purpose | Integration/status |
|---|---|---|
| O*NET 31.0 | [onetcenter.org/database.html](https://www.onetcenter.org/database.html) | Downloaded source files are transformed locally into CSV catalogs. The live matcher and career catalog read local generated O*NET-derived files; no O*NET API request occurs per user search. O*NET is the primary runtime occupation/skill basis. |
| ESCO v1.2.1 | [European Commission ESCO download](https://esco.ec.europa.eu/en/use-esco/download) | Source/processed ESCO files and normalization scripts are present. The main runtime matcher is documented and implemented against O*NET, not a live ESCO API. |
| Adzuna job search | [Developer portal](https://developer.adzuna.com/), [search API docs](https://developer.adzuna.com/docs/search) | Optional backend API integration using `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`, `ADZUNA_COUNTRY`; source in `LiveJobSearchService.java`. It searches listings and sends users to the listing redirect URL; applications are not submitted inside this app. Local credential entries were detected as placeholders, and the running container returned 404 for the new route, so live results are not verified/available currently. |
| OpenAI-compatible Chat Completions | Default base `https://api.openai.com/v1`; adapter calls `/chat/completions`. | Optional server-side `OpenAiCareerProvider.java`; model default `gpt-4o-mini`, configured with `CAREER_AI_API_KEY`, `CAREER_AI_BASE_URL`, `CAREER_AI_MODEL`. Used for mentor and interview feedback only when configured and reachable. The key is not a frontend variable. Runtime success is unverified. Local fallback responses remain available. |
| OpenLearn / The Open University | Example catalog URLs in `data/resources/skill_resources.json`, e.g. `https://www.open.edu/openlearn/...` | Curated links shown to users for learning. The browser opens these websites; the app does not ingest course content or call an OpenLearn API. |
| GitHub | Repository is hosted at the URL supplied with the task; `.github/workflows/ci.yml` uses GitHub Actions. | Source/version control and CI configuration. Does not host the running application based on repository evidence. |
| Docker Hub base images | MySQL `mysql:8.4`, Node `node:22-alpine`, Nginx `nginx:1.29-alpine`, Java `eclipse-temurin:24-jre`. | Docker build/runtime dependencies, not application data portals. |

No evidence of LinkedIn, Indeed, Naukri, Google Jobs, cloud database, hosted backend, OAuth identity provider, or live O*NET/ESCO API integration was found in the application source. References to job sites in UI/documents do not by themselves mean those sites are connected.

## 5. Speech-to-Text and Text Conversion

The interview voice feature uses browser APIs in `frontend/src/pages/CareerToolsPages.jsx` (`useInterviewVoice`):

1. User clicks **Answer by voice**. The browser first requests microphone permission with `navigator.mediaDevices.getUserMedia({audio:true})`; it immediately stops the acquired media tracks after checking access.
2. Speech is recognized by `SpeechRecognition` or `webkitSpeechRecognition` if the browser exposes it. The code prefers a locally available/downloadable language pack (`en-IN`, then `en-US`) when `Recognition.available/install` exist, setting `processLocally`; otherwise it invokes the browser's regular speech recognition implementation.
3. The recognition event's `transcript` text is copied into the React answer state/textarea. The existing interview API receives the recognized text through the same answer endpoint as typed text.
4. For reading the question aloud, the browser uses `speechSynthesis` and `SpeechSynthesisUtterance` with `en-IN`.
5. There is no audio-upload endpoint, backend audio processing, MediaRecorder flow, or stored audio file found. Guest reflections are stored as text drafts in `sessionStorage`; signed-in interview answers and feedback are persisted as account interview records.

Recognition availability, local language packs and online recognition behavior depend on browser/OS/network. Source includes permission, no-speech and network error messages. The voice feature is browser-native; it is not a custom speech model or project-owned speech API.

## 6. Database and Data Management

- **Database:** MySQL 8.4 container. Optional for guest profile/matching; required for account-backed auth and persistent user workspaces.
- **Schema management:** Flyway migrations V1–V7; JPA/Hibernate is not used. Repositories use Spring `JdbcTemplate` and explicit SQL.
- **Schema:** 15 created tables across migrations, plus additive `ALTER TABLE` changes:

| Table | Purpose / relationship |
|---|---|
| `users` | Accounts, role/status and account timestamps. |
| `refresh_tokens` | Hashed rotating refresh-token records tied to users. |
| `student_profiles` | JSON profile plus target role and completeness; one row per user. |
| `match_sessions` | Profile snapshots and career-match result snapshots per user. |
| `match_results` | Ranked results tied to a match session. |
| `saved_careers` | User-saved occupation and JSON career snapshot. |
| `roadmap_items` | User roadmap items and completion state. |
| `career_assessments` | Assessment JSON and recommendation snapshots. |
| `resume_analyses` | Extracted resume JSON and analysis report per user. |
| `skill_gap_progress` | Learning/Learned status keyed by user, role and skill. |
| `career_tool_records` | JSON-backed roadmap, project, mentor, interview and job-description tool records. |
| `job_applications` | Manually tracked or imported job listing/application records per user. |
| `admin_user_notes` | Internal notes associated with users and admin authors. |
| `admin_audit_logs` | Admin moderation/access action history. |
| `admin_content_items` | Admin-managed JSON content registry. |

Foreign keys scope dependent rows to users, sessions and admin actors; account repositories include user ID in reads/writes. Career datasets are local CSVs rather than SQL reference tables. `data/processed/` currently contains generated O*NET/ESCO cleaned CSVs and career catalogs; raw data is documented as Git-ignored. Guest browser data uses `localStorage`/`sessionStorage`; `POST /api/me/import-local` migrates eligible guest state into a signed-in account.

## 7. Tools that Display or Visualize Results

- The React frontend renders role cards, profile forms, resume reports, skill gaps, roadmaps, interview feedback and application boards. Results are delivered from Spring Boot endpoints or browser state.
- Recommendation, skill-gap, roadmap and ATS visualizations are implemented using custom React components plus SVG/HTML/CSS. No Chart.js, Recharts, D3, Plotly.js or third-party dashboard product is used in the frontend.
- Career role detail/search results come from the local `CareerCatalogService` CSV catalog. Match results come from Python matcher output through Spring Boot. Resume and job-description results are computed locally. Learning resources are curated JSON records with external links. Adzuna listings would be API results if credentials and runtime are working.
- Exploratory offline dataset plots use Matplotlib/Seaborn in `data_processing/explore_data.py`; they are not the product dashboard's rendering engine.

## 8. Deployment and Development Tools

| Tool | Repository/runtime evidence | Status |
|---|---|---|
| Git / GitHub | `.git`, supplied GitHub repository, `.github/workflows/ci.yml` | Version control and CI configured. Current deployment to a public host is not configured. |
| Docker / Compose | `docker-compose.yml`, `backend/Dockerfile`, `frontend/Dockerfile` | Defines MySQL, Spring/Python backend and Nginx/React frontend. Current runtime has been affected by full C: drive/read-only Docker storage; new backend route is not in the running container. |
| Maven | `backend/pom.xml`; builds Spring Boot JAR | Backend build/package tool. A package build succeeded with tests skipped during this work; tests were not run as part of this audit. |
| npm | `frontend/package.json`, `package-lock.json` | Frontend dependency manager, dev/build/test scripts. |
| Python pip / pytest | `requirements.txt`, `backend/requirements-runtime.txt`, `pytest.ini` | Data tools and Python tests. Runtime backend installs only NumPy and pandas from its runtime requirements. |
| GitHub Actions | `.github/workflows/ci.yml` | Configured Python, Java, frontend checks, audit and OWASP dependency check on push/PR/manual run. CI pass status is not asserted here. |
| Dependabot | `.github/dependabot.yml` | Weekly npm, Maven and GitHub Actions dependency update configuration. |
| Playwright | `frontend/e2e/career-journey.spec.js` | E2E test is configured; requires running stack, data and browser install. E2E runtime was not verified. |
| Hosting/cloud | No deployment manifest/provider configuration found | Not verified / no hosted deployment evidenced. Local ports are 8081 (web) and 8091 (API); MySQL is internal to Compose. |

## 9. Consolidated Technology Stack

| Category | Technology / Tool / Portal | Version | Purpose | Actual usage status |
|---|---|---:|---|---|
| Languages | JavaScript / JSX, Java, Python, SQL, CSS | ES modules; Java 24; local Python 3.15; MySQL SQL | UI, APIs, matching/data preparation, migrations and styling | Implemented |
| Frontend | React, React DOM | 19.3.1 | UI components and pages | Implemented |
| Routing | React Router | 7.18.4 | SPA navigation | Implemented |
| Frontend build | Vite, React plugin | 7.3.7, 5.2.0 | Development/build | Implemented |
| UI styling | CSS, SVG | Browser standards | Theme, layout, custom charts/icons | Implemented |
| State | React hooks/context | React version above | Auth/UI state | Implemented |
| HTTP | Fetch API | Browser API | Frontend-to-backend calls | Implemented |
| Backend | Spring Boot / MVC / Security / JDBC | 3.5.5 parent; dependency versions managed by Boot | REST, authorization, persistence | Implemented; auth conditional |
| Validation | Jakarta Validation | Spring-managed | Request validation | Implemented |
| Resume parser | Apache PDFBox | 3.0.8 | Text extraction from PDFs | Implemented, heuristic analysis |
| OpenAPI | Springdoc | 2.10.0 | Swagger/API docs | Configured |
| Database | MySQL | 8.4 image | Account data | Optional by auth configuration; runtime currently impacted |
| Migrations | Flyway core + MySQL | Boot-managed | Schema V1–V7 | Implemented when auth enabled |
| SQL access | Spring JDBC / JdbcTemplate | Boot-managed | SQL repositories | Implemented; no ORM |
| Python analytics | pandas, NumPy | Minimums `>=2.2.0`, `>=2.1.0` | CSV/Excel processing, matching | Used |
| Python workbook | openpyxl | `>=3.1.0` | Excel reader | Used by pipeline |
| EDA | Matplotlib, Seaborn | `>=3.9.0`, `>=0.13.0` | Offline data plots | Used in exploration scripts |
| Testing | Vitest, Testing Library, JUnit/Spring Test, pytest | Listed in manifests | Unit/component tests | Configured; not all run in this audit |
| Browser E2E | Playwright | 1.64.1 | User flow test | Configured, runtime unverified |
| Data | O*NET | 31.0 documented | Occupation/skill/interest source | Local processed data used; no live API |
| Data | ESCO | v1.2.1 documented | Additional skill/occupation preprocessing | Files/pipeline present; not main runtime matcher |
| Job service | Adzuna Search API | API v1 path in code | Optional live job listings | Source implemented; credentials placeholders, runtime 404/unverified |
| Optional LLM | OpenAI-compatible Chat Completions | Configurable; default model `gpt-4o-mini` | Mentor/interview feedback | Optional; runtime not verified |
| Learning links | OpenLearn | Curated URLs | Open course/resource pages | Link-out only |
| Containers | Docker Compose, Nginx, Temurin, Node images | Tags in compose/Dockerfiles | Local orchestration/static serving | Configured; Docker storage issue prevents latest rebuild |
| CI | GitHub Actions / Dependabot | Workflow actions use major tags | CI and dependency updates | Configured; live result not verified |

## 10. Architecture and Data Flows

### Architecture

```text
Browser (React / React Router / CSS)
       │ fetch('/api/...')
       ▼
Nginx in Docker (or Vite proxy in development)
       │ /api proxy
       ▼
Spring Boot REST API (Java)
       ├── Python matcher subprocess (JSON stdin/stdout)
       │      └── pandas/NumPy + generated O*NET CSV catalogs
       ├── Local CSV/JSON catalogs (careers, projects, resources)
       ├── MySQL 8.4 through JdbcTemplate + Flyway (auth mode only)
       ├── Optional OpenAI-compatible API (mentor/interview text)
       └── Optional Adzuna API (live job listings; currently unverified)
       ▼
JSON results → React screen; resource/apply links open external sites
```

### Workflows

- **Career recommendation:** ratings/interests → `/api/matches` → Java `MatcherBridge` starts Python CLI → matcher loads local O*NET CSVs → weighted match scores, RIASEC bonus and skill gaps → enriched recommendation cards → optionally saved to MySQL.
- **Skill gaps:** selected target role + profile ratings + latest extracted resume skills → Java reads that role's local catalog requirements → compare current O*NET-scaled level with required level; priority labels and resource matches → display charts/tags and allow Learning/Learned status persistence.
- **Resume:** user uploads PDF → authenticated Spring endpoint validates PDF and size → PDFBox extracts text → Java regex/heading/keyword heuristics create extracted fields and ATS-style report → report stored in MySQL and shown in React. No audio or resume file is sent to an external provider.
- **Interview:** Spring creates template questions from role/type/difficulty/skill gaps → browser optionally speaks question and recognizes user speech → transcript becomes ordinary text answer → backend applies local rubric and may call configured LLM for additional feedback → answer/report stored as career-tool record.
- **External job search:** target role and location → `/api/me/jobs/search` → backend calls Adzuna with server-side credentials → result titles, companies, description snippets and redirect links → user saves listing as a `Saved` application and applies externally. Current running backend returned 404 for this API route; do not demo as currently working until container is rebuilt and credentials work.
- **Auth/persistence:** React login/signup → Spring auth → BCrypt password verification/hash; HS256 access JWT returned to frontend memory; refresh token in role-specific HttpOnly cookie and token hash in MySQL; bearer token + CSRF header for protected mutations; security checks USER/ADMIN and ownership at API/repository level.

## 11. What Is Actually Implemented vs What Is Only Optional or Referenced

### Implemented in source

- React career workspace, profile, assessment, dashboards, recommendations, target role, resume report, skill gaps, roadmap, projects, mentor, interview, job-description analysis, tracker and admin screens/APIs.
- Spring Boot REST service; Python subprocess matcher; local data processing; deterministic scoring and heuristics; PDFBox parsing; MySQL schema and Flyway migrations; account-scoped records; browser voice APIs.
- CI workflows, Docker Compose manifests, test suites and local run/build scripts are present.

### Conditional or optional

- MySQL-backed accounts, user/admin login, saved histories and admin console require auth/environment/database/JWT configuration. Guest matching and browser-local profile mode do not require account persistence.
- OpenAI-compatible generation is optional; without a valid server-side key the app uses deterministic local fallbacks. It does not power core career matching or job-description scoring.
- Adzuna job lookup is optional and needs real credentials. The current local `.env` was checked without exposing values; its Adzuna entries match placeholder patterns. The backend source was compiled, but the running Compose backend logged 404 for `/api/me/jobs/search`. Therefore this is not a verified working integration at this audit point.
- Voice recognition depends on the browser and OS; local language packs are optional. No custom speech backend exists.

### Referenced / not established as a running integration

- O*NET and ESCO are downloaded data sources, not live APIs queried on each request.
- No trained ML/AI model exists. No model accuracy or matching accuracy is claimed.
- No live job-board integrations other than the newly coded Adzuna adapter are evidenced; no in-app application submission exists.
- No cloud hosting/deployment service, cloud database or external auth service is configured.
- `plotly`, `Jinja2`, and `tqdm` are declared in Python dependencies but no product use was found; `jinja2` is marked future in requirements. `plotly` is not the React chart layer.

### Contradictions and current runtime limitations

- Older README wording describes OpenAI as “in later phases”; current source has an optional server-side provider adapter. Describe it as optional and runtime-unverified.
- Current source now has an Adzuna adapter, but its generated JAR/container was not brought up to date. Recent Compose build failed while Docker storage metadata was read-only, and the C: drive was reported at zero free space. Existing service state may still be the older image.
- `mvn -DskipTests package` compiled the backend successfully during the recent fix; the command explicitly skipped tests. Frontend `npm run build` succeeded. No claim is made that all unit/E2E/CI tests passed or that live external APIs succeeded.
- The local processed data catalogs exist in this workspace. README states raw data and processed outputs are excluded from Git, so a clean clone needs licensed O*NET/ESCO files and the documented pipeline before the matcher can run.

## Quick Viva Reference Lists

**External portals:** O*NET (offline occupation/skill source); ESCO (offline preprocessing source); Adzuna (optional live job listings, not currently verified); OpenAI-compatible provider (optional mentor/interview text); OpenLearn (curated learning links opened in browser); GitHub Actions (CI).  
**Python model/algorithm:** no trained model; `CareerMatcher` deterministic weighted skill coverage + capped RIASEC bonus + prioritized gaps; Python pandas/NumPy. Additional deterministic rules live in Java.  
**Speech technologies:** `getUserMedia` permission check, browser `SpeechRecognition`/`webkitSpeechRecognition`, optional browser local processing, `speechSynthesis`; no audio upload/backend speech API.  
**Databases/storage:** MySQL 8.4 + Flyway when auth is enabled; generated local CSVs/JSON; guest `localStorage`/`sessionStorage`; signed-in data in MySQL.  
**Presentation-safe statement:** “The platform combines a deterministic O*NET-based Python matching engine with a Java Spring Boot API and React interface. AI text feedback and live job listings are optional external integrations; their credentials/runtime status must be verified before presenting them as active.”
