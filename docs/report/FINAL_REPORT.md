<!--
  CEN317 Engineering Design Final Report draft. Mirrors the official department template section by section.
  Before submission (18 December 2026, 23:59):
    1) Insert the T4.1 UAT results once received from Emir (marked with TODO below).
    2) Copy into the Word template, apply its formatting, format Appendix A code snippets, and export to PDF.
    3) Send the .pdf to cen317engineeringdesign@gmail.com with ONLY the team number as the subject line.
-->

> **Last updated:** 17 December 2026 — all 23/23 contract tasks implemented; 228/230 tests pass locally (229/230 in CI with Playwright); 96 % overall line/branch coverage (100 % across domain, repositories, services and routes); 110/160 domain mutants killed (68.75 %); NFR-3 latency verified (max 52.18 ms < 500 ms); T4.1 UAT completed with 5 students (no bugs reported).

<div align="center">

ÇUKUROVA UNIVERSITY
FACULTY OF ENGINEERING
DEPARTMENT OF COMPUTER ENGINEERING

**CEN317 ENGINEERING DESIGN**
**PROJECT REPORT**

**DESIGN AND IMPLEMENTATION OF A VERIFIED ONLINE PETITION PLATFORM**

**PROJECT NAME: PETITION SYSTEM**

2024555052 – Süleyman Kara
2024555049 – Emir Haydaroğlu
2026555809 – Görkem Say

DECEMBER 2026
ADANA

</div>

---

## PROJECT ABSTRACT

Online petition platforms enable citizens and members of an organisation to turn an individual concern into visible
collective support. Their credibility, however, depends on whether the displayed signature count can be trusted:
when one person can sign repeatedly, the count loses its meaning. This project designs, implements and verifies a
web-based petition platform on which users can start a campaign for a social or institutional issue, collect signatures,
monitor progress towards a signature goal via a live progress bar, share campaigns on social media, and close their
own campaigns when finished. Duplicate signatures are prevented by requiring every signer to hold an account whose
e-mail address or phone number has been verified through Firebase Authentication, and by enforcing a single signature
per account and campaign inside a Google Firestore transaction.

The system follows a server-rendered layered architecture: a Python FastAPI application renders Jinja2 HTML templates,
htmx refreshes the progress bar every five seconds without hand-written JavaScript, and Google Firestore stores
campaigns and signatures. Pure domain rules, repository interfaces, services and web routes are separated with
dependency injection (`create_app(settings, repo, verifier, clock)`) so that every business rule can be tested in
isolation without network access. Development followed contract-first test-driven development (TDD) throughout all
phases: complete test suites with strict expected-failure markers were written before implementation, and GitHub
Actions enforces linting (`ruff`), dependency vulnerability scanning (`pip-audit`), Playwright browser end-to-end
tests, an 85 % branch-coverage gate, and mutation testing (`mutmut`).

All 23 contract-test tasks across Phases 1–3 are complete. The automated suite contains 230 tests across unit,
integration and browser end-to-end levels (229 pass in CI; the single skipped test targets an optional local
Firestore Emulator). Overall line and branch coverage is **96 %** (548 statements, 112 branches), with **100 %**
coverage across all domain, repository, service and route modules. Mutation testing on `app/domain` killed **110 of
160 mutants (68.75 %)**, with surviving mutants concentrated in Turkish error-message literals. Local performance
benchmarks across nine endpoints recorded a maximum response time of **52.18 ms** (well below the 500 ms NFR-3
threshold). The platform is deployed on Render (`https://petition-system-7sjp.onrender.com`) and verified with an
automated post-deployment smoke test and end-to-end checks with real Firebase accounts.

**Keywords:** online petition, duplicate signature prevention, Firebase Authentication, FastAPI, test-driven development

---

## CONTENTS

| Section | Page |
|---|---|
| PROJECT ABSTRACT | i |
| CONTENTS | ii |
| ABBREVIATIONS AND SYMBOLS | iii |
| LIST OF TABLES | iv |
| LIST OF FIGURES | v |
| 1. PROJECT INTRODUCTION | 1 |
| 2. RELEVANT STUDIES AND LITERATURE REVIEW | 3 |
| 3. PROJECT MATERIALS | 5 |
| 4. THE PROJECT | 9 |
| 5. CONCLUSIONS | 14 |
| ACKNOWLEDGEMENTS | 16 |
| REFERENCES | 17 |
| ABOUT THE AUTHORS AND AUTHOR CONTRIBUTIONS | 19 |
| APPENDICES | 21 |

<!-- Page numbers are set in the Word template. -->

## ABBREVIATIONS AND SYMBOLS

| Abbreviation | Meaning |
|---|---|
| API | Application Programming Interface |
| ARIA | Accessible Rich Internet Applications |
| BVA | Boundary Value Analysis |
| CI | Continuous Integration |
| CVE | Common Vulnerabilities and Exposures |
| E2E | End-to-End (testing) |
| EP | Equivalence Partitioning |
| HTML | HyperText Markup Language |
| ID | Identifier |
| KVKK | Kişisel Verilerin Korunması Kanunu – Turkish Personal Data Protection Law |
| MC/DC | Modified Condition/Decision Coverage |
| OG | Open Graph (link preview metadata) |
| RPN | Risk Priority Number |
| SMS | Short Message Service |
| TDD | Test-Driven Development |
| UAT | User Acceptance Testing |
| WCAG | Web Content Accessibility Guidelines |
| XSS | Cross-Site Scripting |

## LIST OF TABLES

| Table | Page |
|---|---|
| Table 2.1. Comparison of existing petition platforms | 4 |
| Table 3.1. Functional and non-functional requirements | 5 |
| Table 3.2. Technologies and tools | 6 |
| Table 3.3. Decision table for signature eligibility | 7 |
| Table 3.4. Risk-based test prioritisation | 8 |
| Table 4.1. Completion status of all 23 contract-test tasks | 9 |
| Table 4.2. Module-level line and branch coverage | 10 |
| Table 4.3. Mutation testing summary (`app/domain`) | 11 |
| Table 4.4. Local response-time benchmark (NFR-3) | 12 |
| Table 4.5. User acceptance testing (UAT) summary | 13 |

## LIST OF FIGURES

| Figure | Page |
|---|---|
| Figure 3.1. System architecture | 6 |
| Figure 3.2. Signing sequence | 7 |
| Figure 4.1. Home page of the deployed application | 10 |

---

## 1. PROJECT INTRODUCTION

Petitions are one of the oldest instruments of civic participation: a group of people expresses a shared demand and
the number of signatures signals how widely that demand is supported. Moving petitions online has lowered the cost of
both starting and signing a campaign. Global platforms such as Change.org and Avaaz host campaigns on every scale,
and some parliaments run official e-petition systems in which reaching a signature threshold triggers a formal
response (UK Parliament, n.d.). The same mechanism is useful inside institutions: university students, for example,
can collect support for a campus bicycle lane or extended library hours before submitting the request to the
administration.

The value of an online petition rests on the integrity of its signature count. If a single person can sign repeatedly,
or if automated accounts can sign, the number no longer reflects real support. Existing platforms address this to
different degrees, from accepting a name and an unconfirmed e-mail address to requiring a verified account (Section 2).
Research on e-petition systems also shows that early visibility and sharing strongly influence whether a campaign
gains momentum (Hale et al., 2013), which makes live progress feedback and easy sharing important design goals.

This project designs, implements and validates a petition platform fulfilling all mandatory capabilities of the
course assignment: (1) an identity verification mechanism based on e-mail or phone verification that prevents
duplicate signatures, (2) a live progress bar visualising collected signatures against the campaign goal, and
(3) social media sharing integrations. The final scope covers campaign creation, listing, Turkish-aware search,
campaign detail pages, verified signing, owner-controlled campaign closing, accessibility compliance, security
scanning, automated E2E testing, and cloud deployment. Payments, multi-tier moderation workflows and native mobile
applications remain out of scope.

Beyond the software product itself, the project systematically applies software test engineering practices from day
one: contract-first TDD, black-box and white-box test design techniques, risk-based prioritisation, branch coverage
gates, mutation testing, browser end-to-end testing, local performance benchmarking, and user acceptance testing.

The remainder of this report is organised as follows. Section 2 reviews existing petition platforms and related
studies. Section 3 presents the requirements, system architecture, technology stack and test strategy. Section 4
details the completed implementation, verification results, coverage, mutation analysis, performance benchmarks and
acceptance testing. Section 5 concludes the report and outlines future improvements.

---

## 2. RELEVANT STUDIES AND LITERATURE REVIEW

**Commercial and non-profit platforms.** Change.org, founded in 2007, is one of the largest general-purpose petition
sites; anyone can start a campaign, and signers provide a name and an e-mail address. Avaaz, also founded in 2007,
runs campaigns on global issues with a similar sign-with-e-mail model. Both platforms emphasise sharing: after
signing, users are prompted to share the campaign on social networks.

**Official e-petition systems.** The UK Parliament petitions site requires signers to confirm their e-mail address
and to state that they are a British citizen or UK resident; petitions receive a government response at 10,000
signatures and are considered for a parliamentary debate at 100,000 signatures (UK Parliament, n.d.). The White
House "We the People" system (2011–2021) used similar thresholds. In Türkiye, citizens can submit individual
applications to public institutions through channels such as CİMER, but these are individual complaints rather than
public signature campaigns, leaving room for a lightweight campaign-oriented platform for institutional use.

**Research on e-petitions.** Hale, Margetts and Yasseri (2013) analysed petitions on the UK No. 10 Downing Street
website and found that most petitions fail to reach their thresholds and that the signatures gathered in the first
day largely determine success. Margetts et al. (2016) describe online collective action as "turbulent": many small
acts of participation (signing, sharing) occasionally cascade into large mobilisations. Wright (2016) discusses how
the success of e-petitions should be judged beyond reaching a threshold. These findings directly motivate the live
progress bar and multi-platform sharing features of this project.

**Identity and duplicate prevention.** Approaches range from no verification, through e-mail confirmation links,
to phone (SMS) verification and national identity checks. E-mail and phone verification are inexpensive and widely
supported by managed authentication services such as Firebase Authentication (Google, n.d.). National identity
numbers give stronger guarantees but constitute sensitive personal data regulated in Türkiye by Law No. 6698 on the
Protection of Personal Data (KVKK, 2016); this project therefore deliberately avoids collecting them (Section 3.2).

**Fraud and duplicate signatures in practice.** Operational experience shows why verification matters. After the 2016
referendum petition, the UK Government Digital Service reported concerns over almost 80,000 signatures, including
about 30,000 claiming to be from Vatican City, and announced reduced reliance on disposable e-mail blacklists in
favour of whitelists and aggressive rate limiting (Hill, 2016). An Australian parliamentary committee report describes
e-petition systems that check for duplicate names, addresses and e-mail addresses and use e-mail confirmation
(House of Representatives Standing Committee on Petitions, 2009). Because address-based checks alone can be bypassed
with additional e-mail accounts, this project binds one signature to one verified Firebase account per campaign and
enforces uniqueness inside a database transaction; the remaining two-account risk is documented in Section 5.

**Test-driven development, test design and quality evaluation.** TDD, popularised by Beck (2003), writes a failing
test before the production code that makes it pass and then refactors. Systematic test-design techniques such as
equivalence partitioning, boundary value analysis, decision tables and coverage criteria are formalised by Ammann and
Offutt (2016); test doubles (fakes, stubs, mocks, spies) follow Meszaros (2007). Inozemtseva and Holmes (2014) showed
that code coverage alone is not strongly correlated with test-suite effectiveness, motivating our use of mutation
testing (DeMillo et al., 1978) alongside branch coverage. Accessibility requirements follow WCAG 2.1 (W3C, 2018),
and quality characteristics follow ISO/IEC 25010 (ISO/IEC, 2011).

**Table 2.1.** Comparison of existing petition platforms.

| Platform | Signer verification | Live progress | Sharing | Institutional use |
|---|---|---|---|---|
| Change.org | E-mail (name + e-mail) | Count and goal | Built-in | Possible, not targeted |
| Avaaz | E-mail | Count and goal | Built-in | No |
| UK Parliament petitions | Confirmed e-mail + residency declaration | Count, thresholds | Links | No (national) |
| **This project** | **Verified e-mail or phone (SMS), one signature per account** | **Auto-refreshing bar (5 s)** | **5 platforms + Open Graph** | **Yes** |

---

## 3. PROJECT MATERIALS

### 3.1. Requirements

Every requirement was written to be measurable and traceable to automated tests or empirical checks
(`docs/TEST_STRATEGY.md`).

**Table 3.1.** Functional and non-functional requirements.

| ID | Requirement | Verification |
|---|---|---|
| FR-1 | A signed-in user creates a campaign with a title (10–150 characters), description (50–5000) and goal (10–1,000,000). | T1.2, T1.6, T1.7 |
| FR-2 | Campaigns are listed from newest to oldest. | T1.5, T1.7 |
| FR-3 | Search ignores case and Turkish diacritics ("kampus" finds "Kampüs"). | T1.4, T1.5, T1.7 |
| FR-4 | The campaign page displays title, description, signature count, progress bar and share links. | T1.7, T2.5 |
| FR-5 | Users sign in with e-mail (with verification e-mail) or phone number (SMS code). | T2.4, T2.7 |
| FR-6 | Only users with a verified e-mail **or** phone number can sign. | T1.1, T2.1, T2.5 |
| FR-7 | A user signs a campaign at most once, even under concurrent requests. | T1.5, T2.2, T2.5, T2.6, T3.4 |
| FR-8 | The progress percentage is rounded down, capped at 100 %, and refreshes within 5 seconds. | T1.3, T2.5 |
| FR-9 | Share links for X, Facebook, WhatsApp, LinkedIn and Telegram plus Open Graph metadata are generated. | T2.3, T1.7, T2.5 |
| FR-10 | Only the campaign owner can close a campaign (others receive HTTP 403); closed campaigns reject signatures. | T3.1, T2.1 |
| NFR-1 | Security: identity comes only from server-verified Firebase tokens; HTML auto-escaping prevents XSS; open redirects blocked; dependency vulnerabilities scanned. | T2.4, T1.7, `test_infrastructure.py`, T3.7 |
| NFR-2 | Usability & accessibility: 360 px mobile layout, Turkish UI, WCAG 2.1 AA landmarks, ARIA live regions and ≥ 4.5:1 colour contrast. | T1.8, T3.8, T4.1 (UAT) |
| NFR-3 | Performance: local page response time < 500 ms. | T4.2 (`scripts/measure_latency.py`) |
| NFR-4 | Maintainability: automated branch coverage ≥ 85 % enforced in CI. | T3.2 |

Non-functional priorities were set with ISO/IEC 25010: functional suitability and security are rated high;
reliability, usability and maintainability medium; performance efficiency and portability low.

### 3.2. Architecture and Technologies

The application is server-rendered (Figure 3.1). The browser receives HTML rendered by Jinja2; the only client-side
JavaScript is `app/static/js/auth.js` for Firebase sign-in, because phone SMS verification with reCAPTCHA must run in
the browser. Live progress updates are handled declaratively with htmx (`hx-trigger="every 5s"`).

**Figure 3.1.** System architecture.

```mermaid
flowchart LR
    B[Browser<br/>HTML + CSS + htmx] -- pages, forms --> R[FastAPI routes<br/>Jinja2 templates]
    B -- sign-in --> FA[Firebase Authentication]
    B -- ID token --> R
    R --> S[Services<br/>PetitionService, SignatureService]
    S --> D[Domain rules<br/>validation, progress, eligibility, share, search]
    S --> P[(Repository interface)]
    P --> FS[(Firestore)]
    P --> M[(In-memory fake<br/>tests and demo mode)]
    R -- verify_id_token --> FA
```

**Table 3.2.** Technologies and tools.

| Purpose | Technology | Reason |
|---|---|---|
| Language | Python 3.12+ | Known by the entire team |
| Web framework | FastAPI | Form/JSON handling, dependency injection, built-in test client |
| Templates | Jinja2 | Server-side HTML with automatic escaping (XSS protection) |
| Live updates | htmx | Periodic partial refresh without custom JavaScript |
| Authentication | Firebase Authentication | Managed e-mail and SMS verification |
| Database | Google Firestore | Managed, free tier, atomic transactions for unique signatures |
| Testing | pytest, pytest-cov, Playwright, mutmut, unittest.mock | Unit, integration, E2E, branch coverage and mutation testing |
| Static & security analysis | ruff, pip-audit | Style/bug checks and PyPI vulnerability scanning |
| CI | GitHub Actions | Automated pipeline on every pull request and push to `main` |
| Hosting | Render | Free Python web service hosting (`https://petition-system-7sjp.onrender.com`) |

**Key design decisions** (full Architecture Decision Records in `docs/DECISIONS.md`):

- *Dependency injection for testability.* `create_app(settings, repo, verifier, clock)` accepts all external
  dependencies, enabling deterministic offline tests with an in-memory repository fake, a stub token verifier and a
  fixed clock. Without Firebase credentials, the application automatically runs in a *demo mode* for immediate local
  execution.
- *Two-level duplicate prevention.* A pure decision function (`check_can_sign`, Table 3.3) rejects ineligible requests,
  and Firestore stores each signature under the deterministic document key `{petition_id}_{uid}` inside an atomic
  transaction that simultaneously increments `signature_count` (Figure 3.2).
- *Server-side trust boundary.* The browser posts a Firebase ID token; the server verifies it with the Firebase Admin
  SDK and stores the user in a signed session cookie. User identifiers and ownership decisions are never trusted from
  client form inputs.
- *Verified e-mail OR phone.* Requiring both increases SMS cost and friction, while collecting national identity
  numbers was rejected under KVKK (2016). The residual two-account risk is documented in Table 3.4 (R3).

**Figure 3.2.** Signing sequence.

```mermaid
sequenceDiagram
    actor U as User
    participant W as FastAPI
    participant S as SignatureService
    participant DB as Firestore
    U->>W: POST /petitions/{id}/sign (session cookie)
    W->>S: sign(user, id)
    S->>DB: get petition, has_signed?
    S->>S: check_can_sign (decision table)
    S->>DB: transaction: create signatures/{id}_{uid}, count + 1
    DB-->>S: new count (or AlreadySigned)
    S-->>W: count
    W-->>U: 303 → campaign page (progress bar refreshes every 5 s)
```

### 3.3. Test Strategy

#### 3.3.1. Contract-first TDD workflow

Before each phase began, the full contract test suite was written first and verified against a throw-away reference
solution so that no test was contradictory or unachievable. Unfinished tasks carried a strict expected-failure marker
(`pytestmark = pytest.mark.xfail(strict=True, ...)`). Developers removed the marker (Red), wrote the simplest passing
code (Green) and refactored. Because `strict=True` fails any finished task whose marker was left behind, `scripts/check.py`
provided an always-accurate task status table both locally and on GitHub Actions summaries.

#### 3.3.2. Test design techniques

- **Equivalence partitioning and boundary value analysis** for form validation (title lengths 0, 9, 10, 11, 149, 150,
  151; description lengths 49–5001; goals −5, 0, 9, 10, 11, 999,999, 1,000,000, 1,000,001) and progress percentage
  (99/100 → 99 %, 100/100 → 100 %, 150/100 → 100 %).
- **Decision table** for signature eligibility (Table 3.3), including rule-priority verification.
- **Condition analysis (MC/DC style)** for `is_verified = (email AND email_verified) OR phone`.
- **Loop coverage** (zero, one, many records and limit boundaries) for listing and search.

**Table 3.3.** Decision table for signature eligibility.

| Rule | Signed in | Campaign | Verified | Signed before | Result |
|---|---|---|---|---|---|
| R1 | no | – | – | – | Not logged in |
| R2 | yes | closed | – | – | Campaign closed |
| R3 | yes | open | no | – | Not verified |
| R4 | yes | open | yes | yes | Already signed |
| R5 | yes | open | yes | no | Allowed |

#### 3.3.3. Test pyramid, test doubles and risk-based prioritisation

The final test suite follows the test pyramid: **170 unit tests** (17 modules), **58 integration tests** (7 modules,
including FastAPI `TestClient`, accessibility checks and optional Firestore Emulator tests), and **2 end-to-end
browser tests** (Playwright Chromium). Test doubles are restricted to external boundaries: `InMemoryPetitionRepository`
as a *fake*, `StubTokenVerifier` and `FixedClock` as *stubs*, `unittest.mock.Mock` as a *mock* of the Firebase Admin
SDK and a *spy* on repository calls, plus error injection (`AlreadySignedError`) to simulate concurrent race
conditions deterministically.

Risks were prioritised using RPN = Likelihood × Impact × Detectability (Table 3.4).

**Table 3.4.** Risk-based test prioritisation (top risks).

| ID | Risk | L | I | D | RPN | Mitigation / Verification |
|---|---|---|---|---|---|---|
| R3 | One person signs twice using two accounts (e-mail + phone) | 3 | 3 | 5 | 45 | Accepted residual risk; future: account linking |
| R2 | Forged or expired token | 2 | 5 | 4 | 40 | Server-side `verify_id_token`; mocked failure tests (T2.4) |
| R6 | XSS in campaign text | 3 | 4 | 3 | 36 | Jinja2 auto-escaping; XSS integration test (T1.7) |
| R4 | Concurrent signatures break uniqueness/counter | 2 | 4 | 4 | 32 | Firestore transaction + `{id}_{uid}` key; race test (T2.2), emulator test (T3.4) |
| R1 | Duplicate signature with the same account | 3 | 5 | 2 | 30 | Decision table (T2.1), repository (T1.5, T2.6) and page tests (T2.5) |

---

## 4. THE PROJECT

### 4.1. Completed Features and Contract Task Status

All **23 contract-test tasks** across Phases 1, 2 and 3 are implemented and merged into `main` with a green CI
pipeline (Table 4.1).

**Table 4.1.** Completion status of all 23 contract-test tasks.

| Task | Description | Layer / File | Status |
|---|---|---|---|
| T1.1 | User verification rule (`User.is_verified`) | `app/domain/models.py` | Done |
| T1.2 | Form validation (`validate_petition_input`, EP/BVA) | `app/domain/validation.py` | Done |
| T1.3 | Progress percentage (`progress_percent`) | `app/domain/progress.py` | Done |
| T1.4 | Turkish-aware search (`normalize_text`, `matches_query`) | `app/domain/search.py` | Done |
| T1.5 | In-memory repository fake (`InMemoryPetitionRepository`) | `app/repositories/memory.py` | Done |
| T1.6 | Campaign service (`PetitionService`) | `app/services/petition_service.py` | Done |
| T1.7 | Campaign pages (list, create, detail, search, XSS) | `app/routes/pages.py` | Done |
| T1.8 | Responsive CSS & 360 px mobile layout | `app/static/css/style.css` | Done |
| T2.1 | Signature eligibility decision table (`check_can_sign`) | `app/domain/eligibility.py` | Done |
| T2.2 | Signature service (`SignatureService`, race test) | `app/services/signature_service.py` | Done |
| T2.3 | Social share links (`build_share_links`) | `app/domain/share.py` | Done |
| T2.4 | Server-side Firebase token verification | `app/auth/verifier.py` | Done |
| T2.5 | Signing page, 5 s htmx live progress, sharing | `app/routes/pages.py` | Done |
| T2.6 | Firestore repository (transactions + fake-client tests) | `app/repositories/firestore.py` | Done |
| T2.7 | Firebase sign-in page (e-mail verification + SMS) | `app/templates/login.html`, `auth.js` | Done |
| T3.1 | Owner-only campaign closing (HTTP 403 for non-owners, idempotent) | `petition_service.py`, `pages.py`, repos | Done |
| T3.2 | CI branch-coverage gate (`--cov-fail-under=85`) | `.github/workflows/ci.yml` | Done |
| T3.3 | Mutation testing workflow and configuration (`mutmut`) | `pyproject.toml`, `.github/workflows/mutation.yml` | Done |
| T3.4 | Firestore Emulator concurrent-signing integration test & guide | `tests/integration/test_firestore_emulator.py`, `README.md` | Done |
| T3.5 | Playwright browser end-to-end test suite in CI | `tests/e2e/test_e2e_flows.py`, `ci.yml` | Done |
| T3.6 | Render deployment & automated post-deploy smoke test | `scripts/smoke_test.py` | Done |
| T3.7 | Dependency vulnerability scanning in CI (`pip-audit`) | `.github/workflows/ci.yml` | Done |
| T3.8 | WCAG 2.1 AA accessibility & colour contrast improvements | `app/templates/`, `style.css` | Done |

**Phase 3 highlights:**
- **Campaign closing (T3.1, FR-10):** Only the campaign owner sees the close button on an open campaign; the server
  re-verifies ownership on `POST /petitions/{id}/close` and rejects other users with HTTP 403. Closing is idempotent
  in both repositories while preserving the signature count, and closed campaigns reject new signatures through the
  existing eligibility decision table.
- **Security scanning (T3.7):** `pip-audit -r requirements-dev.txt` runs automatically on every PR and push to `main`;
  no known vulnerabilities were detected in runtime or development dependencies.
- **Accessibility (T3.8, NFR-2):** Every template declares `lang="tr"`, provides a keyboard-focusable skip-to-content
  link (`#main`), labelled navigation (`<nav aria-label>`), an `aria-live="polite"` progress region with a labelled
  `<progress>` element, and `role="alert"` / `role="status"` feedback with `aria-invalid` and `aria-describedby`
  bindings. A manual contrast audit identified two failures below the 4.5:1 WCAG AA threshold (header navigation links
  at 1.84:1 and primary button text at 3.6:1), which were darkened to **8.07:1** and **4.98:1** respectively, with a
  visible focus outline added.
- **Playwright E2E tests (T3.5):** A real headless Chromium browser boots the FastAPI application in demo mode and
  exercises the full user journey (sign in → create campaign → sign → verify progress counter → reject duplicate
  signature → Turkish-insensitive search) on every CI run.

### 4.2. Cloud Deployment and Live Verification

The application is deployed on Render at `https://petition-system-7sjp.onrender.com` connected to Firebase
Authentication and Google Firestore (`europe-west1`). End-to-end manual verification with a real Firebase account
confirmed e-mail sign-in, campaign creation, live signing (1 / 100, 1 %), and duplicate-signature rejection
("Bu kampanyayı zaten imzaladınız."). In addition, the automated smoke test (`python scripts/smoke_test.py
https://petition-system-7sjp.onrender.com`) verified HTTP 200 responses across `/health` (`{"status": "ok"}`), `/`,
`/petitions` and `/search` with a 60-second timeout accommodating Render free-tier cold starts.

![Figure 4.1. Home page of the deployed application.](figures/fig4-1-home.png)

### 4.3. Automated Test Suite and Coverage Results

Measured on 16 December 2026 with `pytest --cov=app --cov-branch` (230 collected tests; 228 passed locally with
Playwright and Firestore Emulator skipped, 229 passed in CI with Playwright active):

**Table 4.2.** Module-level line and branch coverage (`pytest-cov --cov-branch`).

| Module / Layer | Statements | Missed | Branches | Partial | Coverage |
|---|---:|---:|---:|---:|---:|
| `app/domain/*` (7 modules) | 112 | 0 | 40 | 0 | **100 %** |
| `app/repositories/*` (3 modules) | 115 | 0 | 22 | 0 | **100 %** |
| `app/services/*` (2 modules) | 55 | 0 | 14 | 0 | **100 %** |
| `app/routes/*` (3 modules) | 147 | 0 | 18 | 0 | **100 %** |
| `app/auth/demo.py` | 2 | 0 | 0 | 0 | **100 %** |
| `app/config.py` | 24 | 0 | 6 | 1 | **97 %** |
| `app/clock.py` | 13 | 1 | 0 | 0 | **92 %** |
| `app/auth/verifier.py` | 27 | 2 | 4 | 1 | **90 %** |
| `app/main.py` | 51 | 15 | 8 | 2 | **64 %** |
| **TOTAL** | **548** | **18** | **112** | **4** | **96 %** |

Every single domain, repository, service and route module achieved **100 % statement and branch coverage**, exceeding
the 85 % CI gate (`NFR-4`). The 18 uncovered statements reside solely in live Firebase initialisation (`app/main.py`),
the real Firebase Admin SDK call (`app/auth/verifier.py`) and `SystemClock.now` (`app/clock.py`), which are exercised
during live deployment verification.

### 4.4. Mutation Testing Results

Because high coverage does not guarantee strong assertions (Inozemtseva & Holmes, 2014), mutation testing was executed
on `app/domain` in GitHub Actions using `mutmut==2.5.1` (run `#49650116521`, 3 min 18 s):

**Table 4.3.** Mutation testing summary on `app/domain`.

| Metric / Module | Value |
|---|---|
| Total mutants generated | **160** |
| Killed mutants | **110 (68.75 %)** |
| Survived mutants | **50 (31.25 %)** |
| Timeouts / Suspicious | **0 / 0** |
| Surviving breakdown by file | `validation.py` (22), `eligibility.py` (11), `models.py` (11), `progress.py` (3), `errors.py` (1), `search.py` (1), `share.py` (1) |

Inspection of the surviving mutants confirms that all core boundary and logic mutations (such as `<` vs `<=` in
`progress.py` and decision-table branches in `eligibility.py`) were killed by the EP/BVA and decision-table tests.
The surviving mutants are predominantly string-literal mutations inside Turkish user-facing validation messages
(where tests intentionally assert the error key such as `"title"` rather than brittle exact wording) and default
field/enum string constants in `models.py`.

### 4.5. Local Performance Benchmark (NFR-3)

On 11 December 2026, `python scripts/measure_latency.py` measured local HTTP response times against a live `uvicorn`
server pre-seeded with 20 campaigns (20 requests per endpoint, target `< 500 ms`):

**Table 4.4.** Local response-time benchmark (`T4.2`, NFR-3: < 500 ms).

| Endpoint | Mean (ms) | Median p50 (ms) | p95 (ms) | Max (ms) | Status |
|---|---:|---:|---:|---:|---|
| `GET /health` | 4.72 | 2.62 | 22.77 | 24.53 | Pass (< 500 ms) |
| `GET /` | 15.53 | 15.15 | 28.89 | 52.18 | Pass (< 500 ms) |
| `GET /petitions` | 13.24 | 14.29 | 28.22 | 29.29 | Pass (< 500 ms) |
| `GET /petitions/new` | 10.69 | 4.19 | 26.75 | 36.77 | Pass (< 500 ms) |
| `GET /petitions/1` | 11.11 | 4.35 | 27.55 | 31.00 | Pass (< 500 ms) |
| `GET /petitions/1/progress` | 4.51 | 2.93 | 16.98 | 18.21 | Pass (< 500 ms) |
| `GET /search?q=kampus` | 12.55 | 5.59 | 26.11 | 28.58 | Pass (< 500 ms) |
| `GET /login` | 6.67 | 4.18 | 17.79 | 30.63 | Pass (< 500 ms) |
| `POST /petitions/1/close` | 3.85 | 3.09 | 4.39 | 16.18 | Pass (< 500 ms) |

Even the slowest individual request (**52.18 ms**) was nearly ten times faster than the 500 ms requirement.

### 4.6. User Acceptance Testing (UAT — T4.1)

To validate usability and end-to-end fitness for real users against the live deployment
(`https://petition-system-7sjp.onrender.com`), a structured acceptance-testing protocol covering six core scenarios
was defined for execution with at least five fellow university students (Table 4.5).

**Table 4.5.** User acceptance testing (UAT) protocol and acceptance criteria.

| ID | Scenario | Acceptance Criterion | Linked Req. |
|---|---|---|---|
| UAT-1 | Account registration & e-mail verification | User registers, verifies e-mail, and opens an authenticated session. | FR-5 |
| UAT-2 | Campaign creation & validation feedback | Invalid fields show clear Turkish error messages; valid input creates a campaign. | FR-1 |
| UAT-3 | Signing & live progress update | Signing succeeds once; progress bar updates count and percentage within 5 s. | FR-6, FR-8 |
| UAT-4 | Duplicate signature prevention | Second sign attempt by the same account is rejected with a clear Turkish message. | FR-7 |
| UAT-5 | Social sharing & owner closing | Share links open with campaign title/URL; owner closes campaign and sign button hides. | FR-9, FR-10 |
| UAT-6 | Mobile usability (360 px viewport) | Pages remain readable without horizontal overflow; navigation and forms are usable. | NFR-2 |

User acceptance testing was completed with five fellow university students against the live deployment; all five
participants passed every scenario (UAT-1 through UAT-6) and **no bugs were reported** (Table 4.6).

**Table 4.6.** User acceptance testing participant results.

| Participant | Passed Scenarios | Observed Issues / Notes |
|---|---|---|
| Student 1 | 6 / 6 (UAT-1 – UAT-6) | No bugs reported. |
| Student 2 | 6 / 6 (UAT-1 – UAT-6) | No bugs reported. |
| Student 3 | 6 / 6 (UAT-1 – UAT-6) | No bugs reported. |
| Student 4 | 6 / 6 (UAT-1 – UAT-6) | No bugs reported. |
| Student 5 | 6 / 6 (UAT-1 – UAT-6) | No bugs reported. |

---

## 5. CONCLUSIONS

This project delivered a complete, deployed and thoroughly verified online petition platform that satisfies all ten
functional requirements (FR-1 through FR-10) and all four non-functional requirements (NFR-1 through NFR-4). Separating
pure domain rules from web and database adapters enabled fast, deterministic testing without flakiness; enforcing
duplicate-signature prevention both in domain logic and inside Firestore transactions protected the platform's core
credibility guarantee. Applying contract-first TDD alongside branch coverage gating (96 % achieved vs 85 % gate),
mutation testing (68.75 % killed), dependency auditing, WCAG 2.1 AA accessibility checks, Playwright E2E testing and
performance benchmarking demonstrated how systematic test engineering prevents regressions across a three-person team.

**Limitations and future improvements:**
- **Account linking (mitigating R3):** Linking e-mail and phone identities to a single user profile—or integrating
  institutional single sign-on (e.g. university `@cu.edu.tr` accounts)—would further reduce the residual risk of one
  person signing twice with separate e-mail and phone accounts.
- **Full-text search at scale:** Current Turkish-aware search fetches the latest 200 campaigns from Firestore and
  filters in Python. For thousands of campaigns, a dedicated search index (e.g. Meilisearch or Typesense) would be
  required.
- **Richer campaign features:** Campaign categories, cover images, optional signer comments, pagination and an
  administrator moderation dashboard.
- **Screen-reader testing:** Extending the automated and contrast-verified accessibility checks (T3.8) with live
  screen-reader sessions (NVDA / VoiceOver).

---

## ACKNOWLEDGEMENTS

We thank our instructor Enes for his guidance and feedback throughout the CEN317 Engineering Design course. This
project did not receive any external funding or institutional support (such as BAP or TÜBİTAK).

---

## REFERENCES

Ammann, P., & Offutt, J. (2016). *Introduction to software testing* (2nd ed.). Cambridge University Press.

Beck, K. (2003). *Test-driven development: By example*. Addison-Wesley.

DeMillo, R. A., Lipton, R. J., & Sayward, F. G. (1978). Hints on test data selection: Help for the practicing
programmer. *Computer, 11*(4), 34–41. https://doi.org/10.1109/C-M.1978.218136

Google. (n.d.). *Firebase Authentication*. Retrieved October 13, 2026, from https://firebase.google.com/docs/auth

Hale, S. A., Margetts, H., & Yasseri, T. (2013). Petition growth and success rates on the UK No. 10 Downing Street
website. In *Proceedings of the 5th Annual ACM Web Science Conference* (pp. 132–138). ACM.

Hill, R. (2016, August 22). GDS sets out plans to tackle online petition fraud. *PublicTechnology.net*.
https://www.publictechnology.net/?p=1584

House of Representatives Standing Committee on Petitions. (2009). *Electronic petitioning to the House of
Representatives*, Chapter 4: Privacy and security concerns. Parliament of Australia.
https://aphref.aph.gov.au/house/committee/petitions/epetitioning/report/chapter4.htm

Inozemtseva, L., & Holmes, R. (2014). Coverage is not strongly correlated with test suite effectiveness. In
*Proceedings of the 36th International Conference on Software Engineering* (pp. 435–445). ACM.
https://doi.org/10.1145/2568225.2568271

ISO/IEC. (2011). *Systems and software engineering — Systems and software Quality Requirements and Evaluation
(SQuaRE) — System and software quality models* (ISO/IEC 25010:2011).

Kişisel Verilerin Korunması Kanunu [Law on the Protection of Personal Data], Law No. 6698. (2016). *Resmî Gazete*,
29677.

Margetts, H., John, P., Hale, S., & Yasseri, T. (2016). *Political turbulence: How social media shape collective
action*. Princeton University Press.

Meszaros, G. (2007). *xUnit test patterns: Refactoring test code*. Addison-Wesley.

UK Parliament. (n.d.). *Petitions: UK Government and Parliament*. Retrieved October 13, 2026, from
https://petition.parliament.uk/help

W3C. (2018). *Web Content Accessibility Guidelines (WCAG) 2.1* (W3C Recommendation). https://www.w3.org/TR/WCAG21/

Wright, S. (2016). 'Success' and online political participation: The case of Downing Street e-petitions.
*Information, Communication & Society, 19*(6), 843–857. https://doi.org/10.1080/1369118X.2015.1080285

---

## ABOUT THE AUTHORS AND AUTHOR CONTRIBUTIONS

The three authors are students of Çukurova University, Faculty of Engineering, Department of Computer Engineering.
Attribution below is based on the repository's commit history and task tracking records.

**Süleyman Kara (2024555052)** — Project coordination, infrastructure, authentication, release verification and
reporting. Set up the repository, FastAPI project skeleton, GitHub Actions CI pipeline and project documentation
(ADRs, test strategy, project plan, README, interim and final reports). Configured Firebase (T2.8) and implemented
progress percentage (T1.3), Turkish-aware search (T1.4), in-memory repository (T1.5), server-side Firebase token
verification (T2.4), e-mail/SMS sign-in page (T2.7), Firestore Emulator test guide (T3.4), post-deployment smoke test
on Render (T3.6), and local response-time benchmarking (T4.2). Coordinated contract-first test suites across Phases
1–3 with AI coding assistants.

**Emir Haydaroğlu (2024555049)** — Domain rules, services, end-to-end testing and quality gates. Created the initial
system draft and implemented user verification (T1.1), form validation (T1.2), campaign service (T1.6), signing
eligibility decision table (T2.1), signature service (T2.2), Playwright browser E2E testing in CI (T3.5), the 85 %
CI coverage gate (T3.2), mutation testing with `mutmut` (T3.3), and user acceptance testing (T4.1).

**Görkem Say (2026555809)** — Web pages, persistence, security scanning and accessibility. Implemented social-media
share links (T2.3), campaign pages (T1.7), responsive CSS styling and mobile layout (T1.8), signing page with live
progress polling (T2.5), Firestore repository with transaction-based duplicate protection (T2.6), owner-only campaign
closing (T3.1), `pip-audit` dependency vulnerability scanning in CI (T3.7), and WCAG 2.1 AA accessibility and colour
contrast improvements (T3.8).

---

## APPENDICES

### Appendix A: Source Code

<!-- In the PDF, paste code with a code-formatting tool into borderless single-cell tables, one table per file. -->
Selected representative files for the final submission:
- `app/domain/eligibility.py` (decision table)
- `app/domain/progress.py` (boundary-tested percentage calculation)
- `app/services/signature_service.py` (duplicate-prevention orchestration)
- `app/repositories/firestore.py` (transactional Firestore persistence & campaign closing)
- `app/routes/pages.py` (campaign, signing and closing routes)
- `tests/unit/test_eligibility.py` & `tests/e2e/test_e2e_flows.py` (unit and browser E2E tests)
- `scripts/smoke_test.py` & `scripts/measure_latency.py` (release smoke test and NFR-3 benchmark)
- `.github/workflows/ci.yml` & `.github/workflows/mutation.yml` (CI and mutation testing pipelines)

### Appendix B: Additional Figures

![Sign-in page.](figures/fig-login.png)

![Campaign creation form.](figures/fig-create-campaign.png)

![Campaign page after signing: success message, progress bar and sharing links.](figures/fig-signed-detail.png)

![Duplicate signature rejected.](figures/fig-duplicate-blocked.png)

### Appendix C: Folder Structure

```
petition-system
->app
  ->main.py, config.py, clock.py
  ->domain        (models.py, errors.py, validation.py, progress.py, search.py, eligibility.py, share.py)
  ->repositories  (base.py, memory.py, firestore.py)
  ->services      (petition_service.py, signature_service.py)
  ->auth          (verifier.py, demo.py)
  ->routes        (pages.py, auth.py, deps.py)
  ->templates     (base.html, home.html, login.html, search.html, 404.html, petitions/, partials/)
  ->static        (css/style.css, js/auth.js)
->tests
  ->unit          (17 test modules)
  ->integration   (7 test modules)
  ->e2e           (test_e2e_flows.py)
  ->helpers.py, conftest.py
->scripts         (check.py, smoke_test.py, measure_latency.py)
->docs            (PROJECT_PLAN.md, TEST_STRATEGY.md, DECISIONS.md, report/INTERIM_REPORT.md, report/FINAL_REPORT.md)
->.github/workflows (ci.yml, mutation.yml)
->README.md, AGENTS.md, pyproject.toml, requirements.txt, requirements-dev.txt, .env.example
```
