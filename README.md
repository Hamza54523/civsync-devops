# CivSync — Base Project

Smart Civic Complaint & Incident Coordination System (FYP, Riphah International University).

**Status:** base project only. It proves the stack is connected. No CivSync features
(login screens, reports, incidents, tasks) are built yet — they are added module by module (see WBS).

| Part | Technology | Folder |
| --- | --- | --- |
| Frontend | React 19 + TypeScript + Vite + Tailwind CSS 4 | `frontend/` |
| Backend API | Python 3.12+ + Django 5.2 + Django REST Framework | `backend/` |
| Database | PostgreSQL 16 | (installed on your machine) |

What already exists:
- Custom `User` model (`backend/accounts/models.py`): login by email, one role per user
  (Citizen / Department Officer / System Administrator). Set up now because Django
  cannot switch user models after the first migration.
- Role permission classes (`backend/accounts/permissions.py`) for NFR-01. The API denies
  access by default; only `/api/health/` is public.
- `/api/health/` — confirms Django and PostgreSQL are running.
- A React page that calls `/api/health/` and shows the result.
- 8 automated backend tests.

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
python manage.py test               # expected: "Ran 8 tests ... OK"
python manage.py createsuperuser    # your System Administrator account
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

Check: open http://localhost:5173 — the "System check" box should say
**Backend is running … database: postgresql**. If it shows a red error, Django is not running.

## 5. Everyday commands

| Task | Where | Command |
| --- | --- | --- |
| Start API | `backend/` (venv active) | `python manage.py runserver` |
| Start website | `frontend/` | `npm run dev` |
| Run backend tests | `backend/` | `python manage.py test` |
| After changing a model | `backend/` | `python manage.py makemigrations` then `python manage.py migrate` |
| Check frontend compiles | `frontend/` | `npm run build` |

## 6. Rules for the team

- Never commit `backend/.env` (it holds passwords). `.gitignore` already excludes it.
- Every new API view must use a permission class from `accounts/permissions.py`.
- One feature = one branch = one pull request reviewed by another member.

## 7. Planned modules (Django apps added later)

`accounts` (exists) · `catalog` (departments, categories, service areas, responsibility rules) ·
`reports` · `incidents` (incidents + departmental tasks + status history) · `ai` (classification,
related-report suggestions) · `dashboard`.
