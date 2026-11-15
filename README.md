# Task Manager API

A RESTful task management backend built with Flask, SQLAlchemy, and JWT authentication.

## Setup

1. Create and activate a virtual environment:
   ```bash
   python3.15 -m venv venv
   source venv/bin/activate
   ```
2. Install project dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in your local values:
   ```bash
   cp .env.example .env
   ```
4. Verify routes and run the app:
   ```bash
   FLASK_APP=wsgi.py flask routes
   FLASK_APP=wsgi.py flask run
   ```

## Environment variables

The app reads its configuration from `.env` via `wsgi.py` and `app/config.py`:

* `FLASK_CONFIG`: Selects which configuration class to load (`development`, `testing`, or `production`). Defaults to `development` if unset.
* `JWT_SECRET`: Secret signing key used for issuing and verifying JSON Web Tokens (e.g., `change-me-in-real-env`).
* `DATABASE_URL`: Database connection URI for SQLAlchemy (e.g., `postgresql://user:password@host:5432/dbname`). In `development` mode, it falls back to `sqlite:///dev.db` if unset.

## Migrations

Database migrations will be managed using **Flask-Migrate** (Alembic), which is already wired into `app/extensions.py` and `app/__init__.py`.

* **Current state:** No models or migrations exist yet; the `migrations/` folder and first migration will be initialized once the `User` and `Task` models are created.
