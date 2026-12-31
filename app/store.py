from uuid import UUID

from app.models import Task, TaskCreate


class TaskStore:
    """In-memory task storage. Data is lost on restart and local to one process."""

    def __init__(self) -> None:
        self._tasks: dict[UUID, Task] = {}

    def create(self, data: TaskCreate) -> Task:
        task = Task(title=data.title, description=data.description)
        self._tasks[task.id] = task
        return task

    def list_tasks(self, limit: int) -> list[Task]:
        """Return up to `limit` tasks, oldest first."""
        return list(self._tasks.values())[:limit]

    def get(self, task_id: UUID) -> Task | None:
        return self._tasks.get(task_id)

    def delete(self, task_id: UUID) -> bool:
        """Delete a task. Returns False if it does not exist."""
        return self._tasks.pop(task_id, None) is not None


_store = TaskStore()


def get_store() -> TaskStore:
    return _store
