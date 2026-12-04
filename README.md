# EvacBridge

CPSC 471 project using React + TypeScript (Vite) and Python + Django.

## Requirements

- Node.js 22.12 or newer in the Node 22 release line, with npm
- Python 3.13 (the version used for the current backend setup)
- Git
- A running local MySQL Server and an existing project database

The frontend and backend currently run independently. Django is configured for
MySQL; each member supplies their own connection details in `backend/.env`.

## Clone the repository

```bash
git clone https://github.com/zzdlklzz/cpsc471.git
cd cpsc471
```

If you already have the repository, open a terminal in its root folder.

## Frontend

From the repository root:

```bash
cd frontend
npm ci
npm run dev
```

Open the URL printed by Vite, usually http://localhost:5173.

For subsequent runs, only `npm run dev` is needed. Run `npm ci` again when the
committed dependencies change.

Optional checks, from `frontend/`:

```bash
npm run build
npm run lint
```

## Backend

Open a second terminal at the repository root.

Before installing Python dependencies, ensure the MySQL client development
libraries are available for `mysqlclient`. On macOS with MySQL installed under
`/usr/local/mysql`, use:

```bash
brew install pkg-config
export PKG_CONFIG_PATH="/usr/local/mysql/lib/pkgconfig"
export MYSQLCLIENT_LDFLAGS="-L/usr/local/mysql/lib -lmysqlclient -Wl,-rpath,/usr/local/mysql/lib"
```

Other installations may use a different path. See the
[mysqlclient installation instructions](https://github.com/PyMySQL/mysqlclient#install)
for your platform.

Copy `backend/.env.example` to `backend/.env` if you do not already have one.
Fill in `DB_NAME`, `DB_USER`, and `DB_PASSWORD` using your existing database and
connection credentials. Adjust the host/port if needed. The database name is the
schema name, not the Workbench connection label. Do this before running any
`manage.py` commands. Do not commit `.env`.

### macOS / Linux

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py check
python manage.py runserver
```

### Windows (PowerShell)

```powershell
cd backend
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py runserver
```

Open http://127.0.0.1:8000/api/health to check database connectivity. Use the frontend URL for the application.

Django may warn about unapplied migrations. Application tables are SQL-owned and sessions use signed cookies. Initialize the project tables
using [the SQL setup instructions](backend/sql/README.md); Django migrations do
not load `backend/sql/schema-v2.sql`.

For subsequent runs on macOS/Linux, from `backend/`:

```bash
source .venv/bin/activate
python manage.py runserver
```

On Windows, run `.\.venv\Scripts\python.exe manage.py runserver` instead.
Reinstall from `requirements.txt` when the committed Python dependencies change.

## Database and demo accounts

Follow [backend/sql/README.md](backend/sql/README.md) to load `schema-v2.sql`,
`seed-data.sql` and the operational routines, then, only when deliberately provisioning demo passwords, run from `backend/`
(`set_demo_passwords` resets every current account to `DEMO_PASSWORD`):

```bash
python manage.py set_demo_passwords
python manage.py check_schema
```

## Using both apps together

Start Django on port 8000 and Vite on port 5173. Vite forwards every `/api`
request to Django (see `frontend/vite.config.ts`), so open the app at
http://localhost:5173 and log in there.

Login sessions use a signed cookie, so no Django migration is needed for them.

## Shared helpers for all members

- Backend: `core/auth_helpers.py` has `get_current_user`, `login_required_api`,
  `household_required` and `staff_required`.
- Frontend: `useAuth()` from `src/context/authContext.ts`, the `api()` function in
  `src/api/client.ts`, route names in `src/routes.ts`, and the small router in
  `src/router/`.
- Current behavior is described in [the final report](docs/FINAL_REPORT.md).

## Working locally

- Keep both terminals running to use both apps. Press `Ctrl+C` to stop either server.
- Each person creates their own virtual environment and installs dependencies locally.
- Do not commit `.venv/`, `node_modules/`, `dist/`, local `.env` files, or SQLite databases; Git ignores them.
- Commit dependency changes with `frontend/package-lock.json` and `backend/requirements.txt` as appropriate.

## Folders

```text
frontend/       React + TypeScript application
backend/        Django project and Python requirements
backend/sql/    Schema, sample data and database setup notes
docs/           User guide, presenter instructions and final report
```

## Demonstration documentation

- [Simple household and staff guide](docs/USER_GUIDE.md)
- [Chronological presenter instructions](docs/PRESENTER_GUIDE.md)
- [Final report](docs/FINAL_REPORT.md)
- [Database setup and procedures](backend/sql/README.md)

Existing databases must install the new routines once using `python manage.py install_routines`
from `backend/` with its environment activated. This preserves all table data.
