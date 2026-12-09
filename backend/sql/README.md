# Database setup

Use MySQL 8 and database **EvacBridge**. Django models are unmanaged: migrations do not create these application tables. `schema-v2.sql` is the confirmed 15-table schema; `seed-data.sql` contains the exact Report 3 sample inserts and availability recalculation. Do not use the archived v1 files.

## Existing database (normal startup)

Set `DB_NAME=EvacBridge` and your MySQL connection details in `backend/.env`. From the repository root, install/update the three read procedures once after pulling this change:

```bash
backend/.venv/bin/python backend/manage.py install_routines
backend/.venv/bin/python backend/manage.py check_schema
```

Installation replaces only the three routines; it does not reset tables, records or passwords. The MySQL account needs CREATE ROUTINE, ALTER ROUTINE and EXECUTE privileges in addition to application table access. Re-run installation if `routines.sql` changes. Equivalent SQL-client command:

```bash
mysql -u root -p EvacBridge < backend/sql/routines.sql
```

Then start the backend and frontend as described in the [root README](../../README.md). No database reset is part of normal startup.

## Fresh disposable demonstration database

Only use these commands when deliberately replacing the local dataset. `reset-database.sql` **drops all existing EvacBridge data**. Back up anything you need first. From the repository root:

```bash
mysql -u root -p < backend/sql/reset-database.sql
mysql -u root -p EvacBridge < backend/sql/schema-v2.sql
mysql -u root -p EvacBridge < backend/sql/seed-data.sql
mysql -u root -p EvacBridge < backend/sql/routines.sql
```

Each schema/seed file is loaded once. Initial available spaces are 116, 74, 58 and 100 for shelters 1–4. Exact sample records include placeholder password hashes, which cannot authenticate.

For a deliberately prepared demo database, set `DEMO_PASSWORD` locally, then run:

```bash
backend/.venv/bin/python backend/manage.py set_demo_passwords
```

This resets the password of **every current household account holder and staff account**, not only placeholders. Do not run it on a database whose existing passwords you want to keep. New household signup hashes its own password normally. Find actual staff/household emails in `seed-data.sql`; no password is stored in this guide.

## Files

- `routines.sql`: three parameterized read procedures used by the application.
- `EvacBridge_Report3.sql`: historical standalone report demonstration; independently drops/recreates its database, inserts samples and performs demonstration mutations. It is **not** an additional application setup step. Its historical lowercase database spelling is preserved because the report SQL/appendix were not edited in this pass.
- `schema-v2.sql` and `seed-data.sql`: unchanged application baseline. Do not substitute the full report script.
- `reset-database.sql`: explicitly destructive fresh setup only.

## Troubleshooting: My Shelter says a procedure is not installed

Databases created before `routines.sql` existed have the tables but not the three procedures. My Shelter, shelter search and the staff accommodation pages then report, for example, "The database procedure eb_registrations is not installed". Run `python manage.py install_routines` from `backend/` (table data is kept) and refresh. `python manage.py check_schema` also reports missing procedures. Make sure `DB_NAME` in `backend/.env` names the same database you loaded `routines.sql` into.

## Why routines.sql is needed

`schema-v2.sql` creates tables, `seed-data.sql` adds sample records, and `routines.sql` installs the three stored procedures used by shelter searches, registration lists and occupant views. A database reset removes all three, so reload each file in that order.

For the presentation reset, login preparation and demonstration commands, follow the [presenter guide](../../docs/PRESENTER_GUIDE.md#prepare-the-seeded-starting-state).
