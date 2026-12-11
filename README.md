# CivSync

Smart Civic Complaint & Incident Coordination System (FYP, Riphah International University).

**Status:** Increment 1 + start of Increment 2 —
**5.1 Authentication** (with email verification), **5.2 Configuration**, **5.3 Citizen Reporting**.
Routing, incidents and departmental tasks (5.4 onward) are not built yet.

| Part | Technology | Folder |
| --- | --- | --- |
| Frontend | React 19 + TypeScript + Vite + Tailwind CSS 4 + Leaflet (OpenStreetMap) | `frontend/` |
| Backend API | Python 3.12/3.13 + Django 5.2 + Django REST Framework | `backend/` |
| Database | PostgreSQL 16+ | (installed on your machine) |

The code follows a **5-layer architecture** — see [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).
Which requirement is implemented where, and which test proves it — see [`docs/TRACEABILITY.md`](docs/TRACEABILITY.md).

What exists:
- **5.1 Authentication (UC-01 to UC-05):** registration, **email verification with a 6-digit one-time code**,
  log in / log out, password reset by email link, change password, officer account management.
  Security: hashed passwords, CSRF, rate limits, role checks on every endpoint, security headers,
  security event log (`backend/logs/security.log`).
- **5.2 Configuration:** departments, categories + subcategories, service areas, responsibility rules
  (one primary + supporting departments) — admin screens and citizen information (FR-05, FR-06).
- **5.3 Citizen reporting:** report form with category, description, map pin and up to 3 photos;
  unique reference (CS-YYYY-NNNNNN); My reports; report detail with status history.
- **119 automated backend tests**, including a test that enforces the layer rules.

--- | --- | --- |
| Frontend | React 19 + TypeScript + Vite + Tailwind CSS 4 | `frontend/` |
| Backend API | Python 3.12+ + Django 5.2 + Django REST Framework | `backend/` |
| Database | PostgreSQL 16 | (installed on your machine) |

What already exists:
- **Authentication module (UC-01 to UC-04):** citizen registration, log in / log out,
  password reset by email link, change password, and officer account management by the
  System Administrator (create, edit, deactivate, reactivate).
- Custom `User` model (`backend/accounts/models.py`): login by email, one role per user;
  every Department Officer belongs to one department (database constraint).
- Minimal `Department` model (`backend/catalog/`) with 5 demo Rawalpindi departments.
- Role permission classes (`backend/accounts/permissions.py`) for NFR-01, deny by default.
- React screens with role-based routing (`frontend/src/pages/`).
- 51 automated backend tests.

---

## 1. Install these once

1. **Python 3.12 or newer** — https://www.python.org/downloads/ (on Windows tick "Add python.exe to PATH").
2. **Node.js 22 LTS** — https://nodejs.org/
3. **PostgreSQL 16** — https://www.postgresql.org/download/ (remember the password you set for the `postgres` user).
4. **Git** — https://git-scm.com/

Check: open a new terminal and run `python --version`, `node --version`, `psql --version`, `git --version`.
Each should print a version number.

## 2. Create the database (once)

Open **SQL Shell (psql)** (Windows) or a terminal, log in as `postgres`, then run:

```sql
CREATE USER civsync WITH PASSWORD 'choose-a-password' CREATEDB;
CREATE DATABASE civsync OWNER civsync;
```

`CREATEDB` is needed because Django's tests create a temporary test database.

## 3. Backend setup (folder: `backend/`)

Windows (PowerShell):
```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```
macOS / Linux:
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Now open `backend/.env` and:
- set `POSTGRES_PASSWORD` to the password from step 2;
- set `DJANGO_SECRET_KEY` to a random string. Generate one with
  `python -c "import secrets; print(secrets.token_urlsafe(50))"`.

Then (still in `backend/`, with `.venv` active):
```bash
python manage.py migrate            # creates the tables in PostgreSQL
python manage.py seed_demo_config   # demo departments, categories, areas and responsibility rules
python manage.py test               # expected: "Ran 119 tests ... OK"
python manage.py createsuperuser    # your System Administrator account (email + password)
python manage.py runserver          # API on http://127.0.0.1:8000
```

Check: open http://127.0.0.1:8000/api/health/ — you should see
`{"status":"ok","service":"civsync-api","database":"postgresql"}`.

## 4. Frontend setup (folder: `frontend/`, in a second terminal)

```bash
cd frontend
npm install
npm run dev
```

Check: open http://localhost:5173 — the **Log in** page should appear.

## 4a. Try the modules

In development **no real email is sent**: every email (verification code, reset link) is
**printed in the terminal where Django runs**. Look there for the 6-digit code.

1. **Register + verify (5.1):** *Create an account* → you are taken to *Verify your email* → copy the
   6-digit code from the Django terminal → *Verify email* → log in.
   (Trying to log in before verifying sends you back to the verify page. Codes expire after 10 minutes,
   allow 5 wrong tries, and a new code can be requested every 60 seconds.)
2. **Report a problem (5.3):** as the citizen → *Report a problem* → choose category, type and area
   (the responsible department appears) → describe it → click the map → optionally add photos → *Submit*.
   You get a reference like `CS-2026-000001`; *My reports* lists it.
3. **Configuration (5.2):** log in as the superuser → *Configuration* → tabs for departments, categories,
   subcategories, service areas and responsibility rules. Try adding a second *primary* department for the
   same category and area — it is refused.
4. **Officers (5.1):** *Officers* → *Add officer* (department + temporary password) → log in as the officer →
   forced password change.
5. **Forgot password:** *Forgot password?* on the login page → link printed in the Django terminal.

Limits that are intended: 10 logins/min, 10 code checks/min, 5 resends/min per IP; 10 reports/hour per citizen.

## 4b. Updating an existing copy (Windows, your laptop)

If you already ran the previous version, replace the project folder with the new one **but keep your
`backend/.env`**, then:

```powershell
cd backend
.venv\Scripts\activate
python -m pip install -r requirements.txt     # adds Pillow (photo checks)
python manage.py migrate                      # adds email verification, configuration and report tables
python manage.py seed_demo_config
python manage.py test                         # expected: Ran 119 tests ... OK
cd ..\frontend
npm install                                   # adds leaflet + react-leaflet (the map)
npm run dev
```

Existing accounts are marked as verified by the migration, so they keep working.

## 5. Everyday commands

| Task | Where | Command |
| --- | --- | --- |
| Start API | `backend/` (venv active) | `python manage.py runserver` |
| Start website | `frontend/` | `npm run dev` |
| Run backend tests | `backend/` | `python manage.py test` |
| After changing a model | `backend/` | `python manage.py makemigrations` then `python manage.py migrate` |
| Check frontend compiles | `frontend/` | `npm run build` |
| Reload demo configuration | `backend/` | `python manage.py seed_demo_config` |
| See security events | `backend/` | open `logs/security.log` |

## 6. Rules for the team

- Never commit `backend/.env` (it holds passwords). `.gitignore` already excludes it.
- Put code in the right layer (`api/` → `services/` → `data/`); `python manage.py test` fails if a layer rule is broken.
- Every new API view must use a permission class from `accounts/api/permissions.py`.
- When a requirement is implemented, add its row (code + test) to `docs/TRACEABILITY.md`.
- One feature = one branch = one pull request reviewed by another member.

## 7. Modules

| Module | WBS | State |
| --- | --- | --- |
| `accounts` | 5.1 Authentication | done |
| `catalog` | 5.2 Configuration | done |
| `reports` | 5.3 Citizen reporting | done |
| `routing` / `incidents` | 5.4 Routing, incidents, departmental tasks | next |
| officer workflow | 5.5 | later |
| `ai` | 5.8 classification + related-report suggestions | later |
| `dashboard` | 5.9 | later |
