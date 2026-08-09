"""
Task API — FlyRank Week 3 Assignment (W3 · A3 — Dockerizing your CRUD + Postgres)

A simple CRUD API for managing a to-do list.
Storage: a PostgreSQL database, running as its own Docker container.
The database and its table are created automatically the first time the
app starts, and three example tasks are seeded only if the table is
empty — so restarting the containers no longer wipes your data, and it
never duplicates the seed rows either.

This is the same API as Week 2 / Week 3 (W2 · A1 / W3 · A2) — the
endpoints, request bodies, response bodies, status codes, and error
messages are unchanged. Only the storage layer underneath was swapped
from SQLite to PostgreSQL, and the whole app now runs inside Docker.
"""

from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

import database
from repositories.postgres_repository import PostgresRepository
from services.task_service import TaskService
from routes import tasks as tasks_router
from schemas import TaskCreate, TaskUpdate

# ---------------------------------------------------------------------------
# Lifespan & app setup
# ---------------------------------------------------------------------------


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure the database and seed data exist before accepting requests.
    repo = PostgresRepository()
    repo.initialize_db()

    # Wire repository -> service on app state so routes can access it.
    app.state.task_service = TaskService(repo)

    yield


# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Task API",
    version="1.0",
    description="A simple CRUD API for managing a to-do list, backed by PostgreSQL and Docker.",
    lifespan=lifespan,
)


# Pydantic request models moved to `schemas.py` and imported at module top.


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=400, content={"error": "Invalid request body"})


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/", summary="API info", description="Returns basic information about the API.")
def read_root():
    return {"name": "Task API", "version": "1.0", "endpoints": ["/tasks"]}


@app.get("/health", summary="Health check", description="Returns the server status.")
def health_check():
    return {"status": "ok"}


# Tasks routes are implemented in the routes package — keep API paths
# and behaviour unchanged by delegating to the service layer.
app.include_router(tasks_router.router)

