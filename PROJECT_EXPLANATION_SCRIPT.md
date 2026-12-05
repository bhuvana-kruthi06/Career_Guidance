# Project Explanation Script

**Project:** AI-Powered Personalised Career Guidance and Skill Gap Analysis Platform  
**Based on:** the 12-slide `mpp.pptx` and the current project source.  
**Suggested delivery:** 10–15 minutes; three presenters can divide the slides as shown at the end.

> **Accuracy note for the presentation:** Core career matching, resume review, job-description comparison, roadmap generation and interview scoring use local deterministic rules. The project has an optional OpenAI-compatible provider for mentor/interview text and optional Adzuna job search. Do not call those integrations live unless their credentials and runtime have been checked. O*NET and ESCO are imported data sources, not live APIs called on each request.

## Slide 1 — Title

“Good morning. Our project is the **AI-Powered Personalised Career Guidance and Skill Gap Analysis Platform**. It helps a student explore suitable occupations using their skills and interests, understand what skills they may need to develop, and plan learning activities. In this presentation, we will explain the data pipeline, matching logic, application architecture, security, implemented features and current limitations.”

## Slide 2 — Problem and objectives

“Students often choose a career without a clear comparison between their current skills and the skills used in that occupation. Generic career advice may not explain why a role is suitable or what the student should learn next. Our platform addresses this by comparing a user’s skill profile and interests with occupational data. The objectives are to rank possible careers, calculate a profile-similarity score, show skill gaps, and use those gaps to guide a roadmap. The match score is a comparison signal; it is not a probability of employment or a guarantee of career success.”

## Slide 3 — System architecture

“The interface is a **React** single-page web application built with **Vite**. It sends HTTP requests to a **Java 24, Spring Boot 3.5.5 REST API**. For career matching, Spring Boot starts the Python matcher as a separate process and passes JSON through standard input and output. The Python engine uses the processed local O*NET files. When account mode is enabled, Spring Boot also uses **MySQL 8.4** through JDBC, with **Flyway** migrations. An OpenAI-compatible language-model provider is optional and called from the server. If it is unavailable, local fallback behavior is used.”

“In local development, Vite proxies `/api` requests to Spring Boot. In the Docker setup, Nginx serves the built React site and proxies API requests to the backend. Docker Compose coordinates the frontend, backend and MySQL containers.”

## Slide 4 — Datasets

“The primary occupation and skill source for matching is **O*NET 31.0**, published by the US Department of Labor. The project also includes **ESCO v1.2.1**, the European skills, competences, qualifications and occupations classification, in its data-preparation work. These datasets are downloaded and stored locally. The application does not call O*NET or ESCO live for every user request. O*NET is the main runtime matching basis; ESCO helps with additional data preparation and skill normalization. The datasets use different taxonomies, so mappings between them are approximate and should not be presented as official one-to-one equivalence.”

“The raw input files are treated as source data, and generated files are placed under `data/processed/`. The application expects those processed files to exist locally or be mounted into Docker.”

## Slide 5 — Data-processing pipeline

“The data workflow has four stages. First, the inspection scripts check source files without changing them. Second, cleaning scripts standardize columns and records. Third, a normalization step maps known aliases—for example, ‘JS’ to ‘JavaScript’—while preserving original names and IDs. Similar names are not automatically treated as identical: Java and JavaScript remain separate, and uncertain mappings can be flagged for review. Finally, the build script creates a career-to-skill map and occupation metadata used by the matcher.”

“The main tools are Python, **pandas** and **NumPy**. pandas is used to read, clean, filter and reshape tabular occupation data. NumPy supports numerical operations in the matching calculations. **Matplotlib** and **Seaborn** help visualize distributions during offline exploratory analysis; they are not the charting engine for the live React dashboard.”

## Slide 6 — Technology stack

“The project uses JavaScript and React with CSS for the frontend; Java and Spring Boot for the web API; and Python for dataset preparation and the matching engine. The persistent account database is MySQL, managed through Flyway scripts and accessed with Spring JDBC. PDFBox extracts text from uploaded resumes. Docker Compose provides a local multi-container setup. Testing tools configured in the repository include Vitest, Playwright, Maven/JUnit and pytest.”

“The optional AI component is a server-side OpenAI-compatible Chat Completions adapter. Its model and endpoint can be configured by environment variables. It is intended for mentor and interview text feedback, not the core occupation score. No trained machine-learning model is present in the main matcher. The core matching and report generation are deterministic.”

## Slide 7 — Matching engine

“The user rates skills from one to five. The matcher maps that rating linearly onto the O*NET level scale from zero to seven. For each occupation and skill, it compares the user level with the required level, caps coverage at the requirement, and weights it using the O*NET importance value. It combines the weighted coverage into a percentage and ranks occupations from highest to lowest. If the user’s top RIASEC interest types align with the occupation, the implementation can add a small capped interest bonus. Gaps are prioritized using the size of the level difference multiplied by the skill’s importance.”

“This is a transparent **weighted rule-based scoring algorithm**, not a trained ML model. A high score means the profile covers more of the occupation’s weighted skill requirements. It does not mean the person is guaranteed to get hired. The results can also show missing skills and support the what-if comparison by rerunning the matcher with changed ratings.”

## Slide 8 — Frontend

“The frontend is a React single-page application with URL routing through React Router. It includes career matching and results, career exploration and comparison, roadmap and interview tools, saved careers, settings, and account pages. React state and Context handle page and authentication state; there is no separate Redux store. API requests use the browser Fetch API. Guests can keep profile drafts and preferences in browser storage. When account mode is enabled, signed-in data is loaded and saved through the backend APIs and MySQL.”

“The dashboard charts and icons are built with SVG, HTML and CSS components in the project; a third-party charting library is not used for the dashboard. Vitest and Testing Library are used for frontend component tests, and Playwright is configured for browser end-to-end tests. Configuration does not by itself prove that all tests have passed.”

## Slide 9 — Backend, authentication and protection

“Spring Boot exposes REST endpoints. Examples include `GET /api/health` for health, `GET /api/careers` for the local career catalog, `POST /api/matches` for matching, and `POST /api/what-if` for a scenario comparison. Account routes under `/api/me` support profiles, saved results, resumes, skill gaps, roadmaps, interviews and applications. Admin routes under `/api/admin` are protected for administrator accounts.”

“Authentication is optional and controlled by configuration. When enabled, users register and log in with email and password. Passwords are hashed with BCrypt. The backend issues short-lived **JWT access tokens** and rotating refresh tokens in HTTP-only cookies; refresh-token hashes are stored in MySQL. The frontend keeps the access token in memory and sends it as a bearer token. CSRF protection is used for cookie-based mutations. User and admin refresh cookies have separate names, and the API checks account roles and data ownership. The browser is not supposed to receive API secrets.”

“The backend also applies request-size limits, a match-request rate limit and a cap on concurrent matcher processes. Actual protection is in effect only when the corresponding backend configuration is enabled and set correctly.”

## Slide 10 — Guidance features

“The career match uses the profile, interests and ratings to produce ranked recommendations with explanations and growth areas. The career explorer searches the local occupation catalog and displays requirements. The roadmap generator turns target-role skill gaps into phases, tasks, curated resource links and project suggestions. The AI mentor can use saved career context; if the optional provider is not configured or fails, it uses a local response fallback.”

“Learning links, including OpenLearn resources, are curated in a local JSON catalog and open in the user’s browser. They are links to external learning sites, not course content retrieved through an OpenLearn API.”

## Slide 11 — Job readiness features

“The mock interview lets a user choose a role, interview type and difficulty. Questions and baseline answer feedback are created by local backend logic. The answer rubric checks answer detail, structure and communication with heuristics. Optional AI feedback can supplement that result when configured. For voice input, the browser’s Web Speech API—`SpeechRecognition` or `webkitSpeechRecognition`—converts speech into transcript text. Text-to-speech can read questions aloud. The recognized answer is submitted as text; there is no custom audio-processing backend or audio upload endpoint.”

“The job-description matcher compares pasted text with profile, resume and target-role terms using local keyword matching; it can suggest related roadmap tasks. The application tracker stores application records and presents them in a board with status summaries. The optional Adzuna integration can search external listings if valid server-side credentials are configured and the running backend includes the route. It returns listing links so a user applies on the external site; the platform does not submit applications to employers.”

## Slide 12 — Quality, limitations and future work

“The repository includes Python, Java, frontend and browser-test configurations, plus a CI workflow. We should report only tests that were actually run and passed in the current environment. Important limitations are that skill ratings are self-reported, dataset mappings can be approximate, resume analysis uses extracted text and heuristics, and optional external AI and job APIs depend on credentials and network availability. A scanned resume generally needs OCR because it contains page images rather than selectable text; this project’s PDF parser does not itself perform OCR.”

“Future work includes validating recommendations with real students, improving the occupation-data mapping, adding India-specific labour-market data, and evaluating the scoring approach with a clear study design. To demonstrate the system, we can enter a profile, run a match, open a career, inspect its skill gaps, and show the roadmap. Optional features should be demonstrated only after their service configuration has been verified. Thank you.”

## How the main external and internal services work

| Service / API | Where it runs | What it contributes | Presentation-safe status |
|---|---|---|---|
| O*NET 31.0 data | Local files, processed by Python | Occupations, skills, importance/level values and interest data for matching | Data source; not a live application API |
| ESCO v1.2.1 data | Local data-preparation pipeline | Additional occupation/skill classification and normalization context | Not the main runtime matcher; no live API calls |
| OpenAI-compatible Chat Completions | Backend Java adapter; default endpoint is configurable | Optional mentor/interview text generation | Optional; use only if key and runtime are verified |
| Adzuna Search API | Backend Java service | Optional live job-listing search and external apply links | Requires credentials and current backend route; runtime must be verified |
| OpenLearn | User’s browser via curated URLs | External learning pages | Link-out only; no API ingestion |
| Web Speech API | User’s browser | Speech recognition to text and question speech output | Browser/OS/network dependent; no project audio service |
| Internal REST API | Spring Boot | Matches, accounts, reports and application features | Local application API |

## API groups to name during Q&A

- **Health and discovery:** `GET /api/health`, `GET /api/skills`, `GET /api/careers`, `GET /api/careers/{socCode}`, `GET /api/resources`.
- **Matching:** `POST /api/matches`, `POST /api/recommendations`, `POST /api/what-if`.
- **Authentication:** `GET /api/auth/csrf`; `POST /api/auth/register`, `/login`, `/refresh`, `/logout`; `GET /api/me`.
- **Profile and intelligence:** `/api/me/profile`, `/api/me/assessments`, `/api/me/recommendations`, `/api/me/target-role`, `/api/me/resumes`, `/api/me/skill-gaps`.
- **Career tools:** `/api/me/roadmap`, `/api/me/projects`, `/api/me/mentor`, `/api/me/interviews`, `/api/me/job-descriptions`, `/api/me/applications`, and optional `/api/me/jobs/search`.
- **Administration:** `/api/admin/...` for overview, user management, records, audit logs and content APIs. Admin APIs require the ADMIN role when auth is enabled.

These are internal application endpoints. O*NET and ESCO are local datasets, while the optional AI and Adzuna calls are outbound server-side integrations.

## Authentication explained simply

1. **Register/login:** the browser sends credentials to Spring Boot over the application API.
2. **Password check:** Spring Security’s password encoder stores/checks BCrypt hashes; raw passwords are not stored.
3. **Access token:** after successful login, the API returns a short-lived JWT. The frontend holds it in memory and sends `Authorization: Bearer …` on protected requests.
4. **Refresh session:** a rotating refresh token is placed in an HTTP-only, SameSite cookie, scoped separately for user and admin login. It cannot be read by normal frontend JavaScript.
5. **Authorization:** the JWT filter resolves the account, the API checks USER or ADMIN role, and account data queries use the current user’s ID.
6. **CSRF and logout:** the frontend obtains a CSRF token for protected cookie-related mutations. Logout revokes the stored refresh-token record and clears the relevant cookie.
7. **Optional mode:** when `AUTH_ENABLED` is false, guest functionality can run without database-backed accounts. MySQL and migrations are required for persisted account sessions and histories.

Do not include secret values in slides or screenshots. Configuration names include `AUTH_ENABLED`, `JWT_SECRET`, database variables, `CAREER_AI_API_KEY`, and `ADZUNA_APP_ID` / `ADZUNA_APP_KEY`.

## Three-presenter division

| Presenter | Slides | Main responsibility |
|---|---:|---|
| Member 1 | 1–4 | Motivation, problem, architecture overview and source datasets |
| Member 2 | 5–8 | Data pipeline, stack, scoring algorithm and frontend |
| Member 3 | 9–12 | APIs/authentication, guidance tools, limitations, demo and conclusion |

Each member should know the central distinction: the core matcher is a **Python weighted, rule-based algorithm**; Spring Boot is the Java API and orchestration layer; React is the UI; MySQL persistence and external OpenAI/Adzuna integrations are conditional on configuration.

## Quick faculty questions

**Is the career score an employment probability?** No. It is a weighted profile-to-occupation skill-coverage score.  
**Did you train an ML model?** No. Core matching is deterministic and rule-based; the optional LLM is a separate text-feedback service.  
**Why use both Java and Python?** Spring Boot manages APIs, authentication and persistence; Python handles data processing and matching.  
**Is O*NET called live?** No. The project uses downloaded, processed local occupation data.  
**Does resume analysis call an external AI?** No. PDFBox extracts text and Java heuristics produce the report.  
**Is job search always live?** No. Adzuna requires real credentials and a verified running backend.  
**Does the app store interview audio?** No. Browser speech recognition produces text; the app submits the transcript.  
**Why is MySQL optional?** Guest workflows can run without account persistence; saved user/admin data uses MySQL when auth is enabled.
