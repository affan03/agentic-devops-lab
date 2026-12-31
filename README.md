# agentic-devops-lab

A small FastAPI service with a health check and an in-memory tasks API.

## Setup
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
```

## Run
```bash
.venv/bin/uvicorn app.main:app --reload
```
Interactive docs are at http://127.0.0.1:8000/docs.

## Test
```bash
.venv/bin/pytest
```

## Endpoints
| Method | Path | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/tasks` | Create a task: `title` (1 to 200 characters), optional `description` (up to 2000) |
| GET | `/tasks` | List tasks, oldest first. `limit` is 1 to 100, default 50 |
| GET | `/tasks/{task_id}` | Get a task |
| DELETE | `/tasks/{task_id}` | Delete a task |

Invalid input returns 422 and an unknown task ID returns 404.

Tasks are held in memory: they are lost on restart and not shared between
processes, so run a single worker.
