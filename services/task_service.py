from typing import Optional, List
from fastapi import HTTPException

from repositories.repository import Repository


class TaskService:
    def __init__(self, repo: Repository):
        self.repo = repo

    def get_all_tasks(self) -> List[dict]:
        return self.repo.get_all_tasks()

    def get_task(self, task_id: int) -> dict:
        task = self.repo.get_task(task_id)
        if task is None:
            raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
        return task

    def create_task(self, payload) -> dict:
        title = payload.title
        if not title or not title.strip():
            raise HTTPException(status_code=400, detail="Title is required")
        return self.repo.create_task(title.strip())

    def update_task(self, task_id: int, payload) -> dict:
        existing = self.repo.get_task(task_id)
        if existing is None:
            raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

        if payload.title is None and payload.done is None:
            raise HTTPException(status_code=400, detail="At least one field must be provided")
        if payload.title is not None and not payload.title.strip():
            raise HTTPException(status_code=400, detail="Title cannot be empty")

        new_title = payload.title.strip() if payload.title is not None else existing["title"]
        new_done = payload.done if payload.done is not None else existing["done"]

        return self.repo.update_task(task_id, new_title, new_done)

    def delete_task(self, task_id: int) -> None:
        deleted = self.repo.delete_task(task_id)
        if not deleted:
            raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
        return None
