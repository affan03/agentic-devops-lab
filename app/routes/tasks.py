from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.models import Task, TaskCreate
from app.store import TaskStore, get_store

router = APIRouter(prefix="/tasks", tags=["tasks"])

Store = Annotated[TaskStore, Depends(get_store)]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_task(data: TaskCreate, store: Store) -> Task:
    return store.create(data)


@router.get("")
def list_tasks(
    store: Store, limit: Annotated[int, Query(ge=1, le=100)] = 50
) -> list[Task]:
    return store.list_tasks(limit)


@router.get("/{task_id}")
def get_task(task_id: UUID, store: Store) -> Task:
    task = store.get(task_id)
    if task is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Task not found")
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: UUID, store: Store) -> None:
    if not store.delete(task_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Task not found")
