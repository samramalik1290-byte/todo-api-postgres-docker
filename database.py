import os
import time
from typing import List, Tuple

import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

# Load env early so other modules can import database safely
load_dotenv()

DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")
DB_NAME = os.getenv("POSTGRES_DB", "tasks_db")
DB_USER = os.getenv("POSTGRES_USER", "postgres")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")

# Seed tasks — kept here so init_db can seed on first-run exactly once.
SEED_TASKS: List[Tuple[str, bool]] = [
    ("Learn FastAPI", False),
    ("Build a CRUD API", False),
    ("Push to GitHub", False),
]


def get_connection() -> psycopg2.extensions.connection:
    """Return a fresh connection to PostgreSQL using RealDictCursor."""
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        cursor_factory=RealDictCursor,
    )
    return conn

