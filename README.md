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

## Running with Docker Compose (Flask + PostgreSQL)

### 1. Environment Setup
1. Copy the tracked `.env.example` template to your local `.env` file (`.env` is gitignored and never committed):
   ```bash
   cp .env.example .env
   ```
2. Update `.env` with your own values for the required variables:
   - `FLASK_CONFIG`: Application config mode (`development`, `testing`, or `production`).
   - `JWT_SECRET_KEY`: Secret key used to sign and verify JWT access tokens.
   - `JWT_EXPIRES_SECONDS`: Token lifetime in seconds (defaults to `3600`).
   - `DATABASE_URL`: SQLAlchemy database connection string (when running via `docker-compose.yml`, `DATABASE_URL` is automatically configured for the `web` container as `postgresql+psycopg://taskuser:taskpassword@db:5432/taskdb` against the `db` Postgres service).

### 2. Start the Stack & Run Database Migrations
1. Build the image and start both the `web` (Gunicorn + Flask) and `db` (PostgreSQL 16) services:
   ```bash
   docker compose up --build -d
   ```
2. Apply Alembic database migrations inside the running `web` container:
   ```bash
   docker compose exec web flask db upgrade
   ```

### 3. Verify Endpoints & Data Persistence
1. **Health check:**
   ```bash
   curl -i http://localhost:8000/health
   ```
   Expected: `200 OK` with `{"status": "ok"}`.

2. **Register a user:**
   ```bash
   curl -i -X POST http://localhost:8000/auth/register \
     -H "Content-Type: application/json" \
     -d '{"email": "alice@example.com", "password": "Password123!"}'
   ```
   Expected: `201 Created` with the new user JSON.

3. **Log in to get a JWT:**
   ```bash
   curl -i -X POST http://localhost:8000/auth/login \
     -H "Content-Type: application/json" \
     -d '{"email": "alice@example.com", "password": "Password123!"}'
   ```
   Expected: `200 OK` with `{"access_token": "<JWT>"}` (copy the `access_token` value from the JSON response).

4. **Create a task with the JWT:**
   ```bash
   curl -i -X POST http://localhost:8000/tasks \
     -H "Authorization: Bearer <JWT>" \
     -H "Content-Type: application/json" \
     -d '{"title": "First Compose task", "description": "Persisted in Postgres"}'
   ```
   Expected: `201 Created` with the created task JSON.

5. **Verify persistence across container restarts:**
   Stop and remove the containers (`docker compose down` — without `-v` so the `postgres_data` named volume stays intact), start the stack again (`docker compose up -d`), and fetch `/tasks` with your JWT:
   ```bash
   docker compose down
   docker compose up -d
   curl -i http://localhost:8000/tasks -H "Authorization: Bearer <JWT>"
   ```
   Expected: `200 OK` returning the exact same task you created before `docker compose down`.
