# CivSync

Smart Civic Complaint & Incident Coordination System (FYP, Riphah International University).

**Status:** base project + **authentication module (WBS 5.1)**. Reports, incidents and tasks
are added module by module (see the WBS).

| Part | Technology | Folder |
| --- | --- | --- |
| Frontend | React 19 + TypeScript + Vite + Tailwind CSS 4 | `frontend/` |
| Backend API | Python 3.12+ + Django 5.2 + Django REST Framework | `backend/` |
| Database | PostgreSQL 16 | (installed on your machine) |

What already exists:
- **Authentication module (UC-01 to UC-06):** citizen registration, log in / log out,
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
python manage.py seed_departments   # loads the 5 demo departments
python manage.py test               # expected: "Ran 51 tests ... OK"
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

## 4a. Try the authentication module

1. **Citizen:** click *Create an account*, register, then log in → you land on the citizen home page.
2. **Administrator:** log in with the superuser from step 3 → *Officer accounts* → *Add officer*
   (pick a department, give a temporary password).
3. **Officer:** log in with that email and temporary password → you are forced to change the password,
   then you land on the department page.
4. **Forgot password:** on the login page click *Forgot password?*. In development no real email is
   sent — the email, with the reset link, is **printed in the terminal where Django runs**. Copy the
   link into the browser.
5. **Deactivate:** as administrator, deactivate the officer → the officer can no longer log in.

Too many wrong logins (10 per minute) are blocked for a minute — that is intended.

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

`accounts` (done) · `catalog` (Department exists; categories, service areas, responsibility rules next) ·
`reports` · `incidents` (incidents + departmental tasks + status history) · `ai` (classification,
related-report suggestions) · `dashboard`.
