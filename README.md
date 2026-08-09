# Task API

A simple CRUD (Create, Read, Update, Delete) API for managing a to-do list,
built with **FastAPI**. Data is stored in **PostgreSQL**, and the entire
application — API server and database — runs inside **Docker**. This is
the same API as Week 2 / Week 3 (in-memory list → SQLite → PostgreSQL),
now fully containerized.

## Tech stack

- Python 3.11
- FastAPI
- Pydantic v2
- Uvicorn
- PostgreSQL 16 (via `psycopg2`)
- Docker + Docker Compose

## Why PostgreSQL + Docker?

PostgreSQL is a **client-server** database: it runs as its own process
(here, its own container) and the app connects to it over a network
address instead of opening a local file. Running both the app and the
database in Docker means anyone who clones this repo can start the
*entire* project — API and database — with a single command, without
installing PostgreSQL, Python packages, or anything else on their own
machine.

## Project structure

```
todo-api/
├── repositories/
│   ├── repository.py
│   └── postgres_repository.py
├── routes/
│   └── tasks.py
├── services/
│   └── task_service.py
├── database.py
├── models.py
├── schemas.py
├── main.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```
## Architecture

The project has been refactored to a small layered architecture so the
storage implementation can be swapped without changing the public API.

- **Routes:** Defined in `routes/tasks.py` and mounted by `main.py`.
- **Service layer:** `services/task_service.py` contains business rules
  and validation; it calls the repository for data access.
- **Repository:** `repositories/postgres_repository.py` contains all SQL
  and implements the `Repository` interface (`repositories/repository.py`).
- **Database:** `database.py` manages connections and the boot-time
  `init_db()` routine that creates the table and seeds the first rows.

The API endpoints, request/response shapes, status codes, and error
messages were not changed — only the storage layer was extracted and
implemented using PostgreSQL. This makes it easy to replace PostgreSQL
with a different backend later while keeping the API stable.

This layered architecture demonstrates that only the storage layer changed from the previous assignment. The API routes and service layer remain independent of the underlying database implementation, making it easy to swap storage backends without affecting the public API.

## Installation & running

**Requirements:** Docker Desktop installed and running. Nothing else —
you do not need Python, PostgreSQL, or any pip packages installed on
your host machine.

```bash
# 1. Copy the environment template (skip if .env already exists)
cp .env.example .env

# 2. Build and start everything (API + database)
docker compose up --build
```

The API runs at **http://127.0.0.1:8000**
Interactive Swagger docs: **http://127.0.0.1:8000/docs**

Stop everything with `Ctrl+C`, or in another terminal: `docker compose down`

## The database

- **Where it lives:** inside the `db` container, on a Docker **volume**
  named `postgres_data` — this is what makes the data persist even if
  containers are stopped, removed, or rebuilt.
- **Automatic creation:** the first time the `app` container starts, it
  creates the `tasks` table if it's missing — you don't need to run any
  setup command yourself.
- **Automatic seeding:** exactly three example tasks are inserted, but
  only the very first time (when the table is empty). Restarting the
  containers never adds duplicates.
- **Schema:**

  | Column | Type | Notes |
  |---|---|---|
  | `id` | `SERIAL PRIMARY KEY` | assigned automatically |
  | `title` | `TEXT NOT NULL` | the task's name |
  | `done` | `BOOLEAN NOT NULL` | `false` = not done, `true` = done |

## API Endpoints

| Method | Endpoint       | Description                  | Success | Error codes |
|--------|----------------|-------------------------------|---------|--------------|
| GET    | `/`            | API info                      | 200     | —            |
| GET    | `/health`      | Health check                  | 200     | —            |
| GET    | `/tasks`       | List all tasks                | 200     | —            |
| GET    | `/tasks/{id}`  | Get one task                  | 200     | 404          |
| POST   | `/tasks`       | Create a task                 | 201     | 400          |
| PUT    | `/tasks/{id}`  | Update a task                 | 200     | 400, 404     |
| DELETE | `/tasks/{id}`  | Delete a task                 | 204     | 404          |

All errors return JSON in the form `{"error": "message"}`. Endpoints,
request bodies, response bodies, and status codes are unchanged from the
SQLite version.

## Example requests & responses

**Create a task**
```bash
curl -i -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Buy milk"}'
```
```
HTTP/1.1 201 Created
{"id":4,"title":"Buy milk","done":false}
```

**Missing title**
```bash
curl -i -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" -d '{}'
```
```
HTTP/1.1 400 Bad Request
{"error":"Title is required"}
```

**Task not found**
```bash
curl -i http://localhost:8000/tasks/99
```
```
HTTP/1.1 404 Not Found
{"error":"Task 99 not found"}
```

## Verifying persistence

```bash
# Stop the containers WITHOUT deleting the volume
docker compose down

# Start everything again
docker compose up
```

Visit `http://127.0.0.1:8000/tasks` again — your tasks (including any you
created or modified) are still there, because they live in the
`postgres_data` volume, not inside the container itself.

To wipe the data on purpose (start completely fresh):
```bash
docker compose down -v
```
The `-v` flag deletes the volume too.

## Notes

- Data lives in PostgreSQL, running in its own Docker container — it
  survives container restarts as long as the volume isn't deleted.
- All SQL queries use **parameterized placeholders** (`%s`), so user
  input is never glued directly into a query string.
- Environment variables (database host, name, user, password) are read
  from `.env` — see `.env.example` for the required keys.
