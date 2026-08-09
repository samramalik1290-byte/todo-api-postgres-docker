from typing import Optional, List

from repositories.repository import Repository
import database


def _row_to_task(row) -> dict:
    return {"id": row["id"], "title": row["title"], "done": bool(row["done"]) }


class PostgresRepository(Repository):
    def initialize_db(self, retries: int = 10, delay_seconds: float = 2.0) -> None:
        """Create the tasks table and seed example rows if table is empty.

        This moves all SQL used for initialization into the repository
        so that `database.py` contains only connection logic.
        """
        last_error = None
        for attempt in range(1, retries + 1):
            try:
                conn = database.get_connection()
                try:
                    cursor = conn.cursor()
                    cursor.execute(
                        """
                        CREATE TABLE IF NOT EXISTS tasks (
                            id    SERIAL PRIMARY KEY,
                            title TEXT    NOT NULL,
                            done  BOOLEAN NOT NULL
                        )
                        """
                    )
                    conn.commit()

                    cursor.execute("SELECT COUNT(*) AS count FROM tasks")
                    row_count = cursor.fetchone()["count"]
                    if row_count == 0:
                        cursor.executemany(
                            "INSERT INTO tasks (title, done) VALUES (%s, %s)",
                            database.SEED_TASKS,
                        )
                        conn.commit()
                    return
                finally:
                    conn.close()
            except Exception as error:
                last_error = error
                import time

                time.sleep(delay_seconds)

        raise RuntimeError(
            f"Could not initialize PostgreSQL after {retries} attempts"
        ) from last_error

    def get_all_tasks(self) -> List[dict]:
        conn = database.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM tasks")
            rows = cursor.fetchall()
            return [_row_to_task(row) for row in rows]
        finally:
            conn.close()

    def get_task(self, task_id: int) -> Optional[dict]:
        conn = database.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
            row = cursor.fetchone()
            if row is None:
                return None
            return _row_to_task(row)
        finally:
            conn.close()

    def create_task(self, title: str) -> dict:
        conn = database.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO tasks (title, done) VALUES (%s, %s) RETURNING id, title, done",
                (title, False),
            )
            new_row = cursor.fetchone()
            conn.commit()
            return _row_to_task(new_row)
        finally:
            conn.close()

    def update_task(self, task_id: int, title: str, done: bool) -> dict:
        conn = database.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE tasks SET title = %s, done = %s WHERE id = %s RETURNING id, title, done",
                (title, done, task_id),
            )
            updated_row = cursor.fetchone()
            conn.commit()
            return _row_to_task(updated_row)
        finally:
            conn.close()

    def delete_task(self, task_id: int) -> bool:
        conn = database.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM tasks WHERE id = %s RETURNING id", (task_id,))
            deleted_row = cursor.fetchone()
            conn.commit()
            return deleted_row is not None
        finally:
            conn.close()
