from typing import List
from fastapi import APIRouter, Request

from schemas import TaskCreate, TaskUpdate

router = APIRouter()


@router.get("/tasks", summary="List all tasks", description="Returns every task currently stored.")
def list_tasks(request: Request) -> List[dict]:
    service = request.app.state.task_service
    return service.get_all_tasks()


@router.get("/tasks/{task_id}", summary="Get a task", description="Returns a single task by its id.")
def get_task(task_id: int, request: Request) -> dict:
    service = request.app.state.task_service
    return service.get_task(task_id)


@router.post("/tasks", status_code=201, summary="Create a task", description="Creates a new task with a title.")
def create_task(payload: TaskCreate, request: Request) -> dict:
    service = request.app.state.task_service
    return service.create_task(payload)


@router.put("/tasks/{task_id}", summary="Update a task", description="Updates a task's title and/or done status.")
def update_task(task_id: int, payload: TaskUpdate, request: Request) -> dict:
    service = request.app.state.task_service
    return service.update_task(task_id, payload)


@router.delete("/tasks/{task_id}", status_code=204, summary="Delete a task", description="Deletes a task by its id.")
def delete_task(task_id: int, request: Request):
    service = request.app.state.task_service
    return service.delete_task(task_id)
