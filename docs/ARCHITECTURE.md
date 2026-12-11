# CivSync — Code Architecture (5-layer layered architecture)

This file maps every folder of the code to one of the 5 layers in the architecture diagram,
and states the rules that keep the layers separate. The rules are **checked automatically**
by `backend/core/tests/test_architecture.py`: if someone breaks a rule, that test fails and
names the file and the import that caused it.

## 1. The five layers and where they live

| # | Layer | Responsibility | Where in the code |
|---|-------|----------------|-------------------|
| 1 | **Presentation** | Screens the user sees; sends requests; shows results | `frontend/src/` (React) |
| 2 | **Service (API)** | HTTP endpoints: who may call (roles), checks the request *format*, calls one business function, returns JSON | `backend/<module>/api/` |
| 3 | **Business Logic** | The rules of CivSync (use cases, validation rules, responsibility rules, OTP rules) | `backend/<module>/services/` |
| 4 | **Data Access** | Table definitions (models) and every database query (repositories) | `backend/<module>/data/` |
| 5 | **Data** | PostgreSQL database + stored evidence files | PostgreSQL; schema in `backend/<module>/migrations/`; files in `backend/media/` (private) |

Deployed as **3 tiers**: browser (Layer 1) → Django server (Layers 2–4) → PostgreSQL + file storage (Layer 5).

## 2. How one request travels (example: a citizen submits a report)

```
Layer 1  frontend/src/pages/citizen/SubmitReportPage.tsx      form + map
            └─ frontend/src/services/reportsApi.ts            POST /api/reports/
Layer 2  backend/reports/api/views.py  ReportSubmitView       IsCitizen? request format OK?
            └─ calls submission.submit_report(...)
Layer 3  backend/reports/services/submission.py               active category? inside map area? photos valid?
            └─ calls repositories.create_report(...)
Layer 4  backend/reports/data/repositories.py                 one transaction: report + history + photos
Layer 5  PostgreSQL tables reports_report, reports_status_change, reports_evidence_photo
```

A business-rule failure (e.g. "location outside the service region") is raised in Layer 3 as a
`ServiceError` and turned into a JSON error **in one place** (`backend/core/api/exception_handler.py`).

## 3. Layer rules (enforced by the architecture test)

| Code in… | may use | may NOT use |
|----------|---------|-------------|
| `api/` (Layer 2) | its module's `services/`, `domain.py`, other modules' `api/permissions.py` | any `data/` folder, `django.db` (no queries in views) |
| `services/` (Layer 3) | `data/` of any module, other modules' `services/`, `domain.py` | any `api/` folder, Django REST framework |
| `data/` (Layer 4) | Django models/ORM, `domain.py` | any `api/` or `services/` folder |

Shared by all layers (no logic, no database): `<module>/domain.py` (names such as roles and statuses),
`core/exceptions.py` (business errors), `core/security_log.py` (security event log).

Two small files exist only because Django requires them:
`<module>/models.py` re-exports the models from `data/models.py` so Django can find them, and
`<module>/admin.py` registers tables in Django's built-in admin site (a developer tool, not part of the product).
`catalog/management/commands/` holds setup scripts (`seed_departments`, `seed_demo_config`).

## 4. Backend folder map

```
backend/
├── config/                     project settings and the URL map (not a layer: wiring)
│   ├── settings.py             security settings, throttling, OTP limits, map bounds, logging
│   └── urls.py                 /api/... → each module's api/urls.py
├── core/                       shared, cross-cutting code
│   ├── api/                    L2: health endpoint, exception handler, client_ip helper
│   ├── services/               L3: health check
│   ├── data/                   L4: database ping
│   ├── exceptions.py           ServiceError / NotFoundError / ForbiddenError
│   ├── security_log.py         security events → logs/security.log
│   ├── testing.py              test helpers (users per role, demo configuration)
│   └── tests/                  health test + ARCHITECTURE TEST
├── accounts/                   WBS 5.1 Authentication
│   ├── domain.py               Role, CodePurpose
│   ├── api/                    L2: views (one per use case), serializers (formats), permissions (RBAC), urls
│   ├── services/               L3: registration (UC-01 + OTP), authentication (UC-02), passwords (UC-03, UC-04),
│   │                               officers (UC-05), otp (code rules), validation, notifications (emails)
│   ├── data/                   L4: models (User, EmailVerificationCode), repositories
│   ├── migrations/             L5 schema: 0001–0003
│   └── tests/                  models, auth API, email verification, security
├── catalog/                    WBS 5.2 Configuration
│   ├── domain.py               ResponsibilityType (PRIMARY / SUPPORTING)
│   ├── api/                    L2: citizen read endpoints + admin CRUD endpoints
│   ├── services/               L3: departments, configuration (rules), citizen_info (FR-05, FR-06)
│   ├── data/                   L4: Department, Category, Subcategory, ServiceArea, ResponsibilityRule; repositories
│   ├── migrations/             L5 schema
│   ├── management/commands/    seed_departments, seed_demo_config
│   └── tests/
└── reports/                    WBS 5.3 Citizen reporting
    ├── domain.py               ReportStatus, photo limits
    ├── api/                    L2: submit, my reports, detail, protected photo download
    ├── services/               L3: submission (rules + access), evidence (image checks)
    ├── data/                   L4: Report, ReportStatusChange, EvidencePhoto; repositories
    ├── migrations/             L5 schema
    └── tests/
```

## 5. Frontend folder map (Layer 1)

```
frontend/src/
├── App.tsx                 every screen and which role may open it
├── services/               the ONLY code that calls the API (one file per backend module)
│   ├── http.ts             fetch wrapper: session cookie, CSRF header, error parsing
│   ├── authApi.ts          → backend/accounts/api
│   ├── catalogApi.ts       → backend/catalog/api
│   └── reportsApi.ts       → backend/reports/api
├── types/index.ts          shapes of API responses (match the *Out serializers)
├── auth/                   who is logged in (AuthContext) + route guard (RequireAuth)
├── components/             shared UI pieces: Layout (menu), ui (form fields), MapPicker, Card
├── utils/                  small helpers (date format, map bounds)
└── pages/
    ├── auth/               Login, Register, VerifyEmail, ForgotPassword, ResetPassword, ChangePassword
    ├── citizen/            CitizenHome, SubmitReport, MyReports, ReportDetail
    ├── officer/            OfficerHome (tasks come in WBS 5.5)
    └── admin/              AdminHome, AdminOfficers, AdminConfig
```

## 6. Why the rules matter (for the viva)

- **Replaceable presentation:** a mobile app could call the same Layer 2 API without changing any rule.
- **One place per rule:** e.g. "one primary department per category and area" lives only in
  `catalog/services/configuration.py` (plus a database constraint as a safety net).
- **Testable:** business rules are tested through the API without a browser (119 backend tests).
- **Security in depth:** the browser hides screens (Layer 1), the API checks roles (Layer 2), the services
  check rules (Layer 3) and PostgreSQL constraints block invalid data (Layers 4–5).
