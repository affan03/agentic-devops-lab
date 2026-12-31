from datetime import datetime, timedelta
from uuid import UUID, uuid4

import pytest


def create(client, title="Task", **fields):
    response = client.post("/tasks", json={"title": title, **fields})
    assert response.status_code == 201
    return response.json()


# Create


def test_create_task(client):
    task = create(client, "Buy milk", description="Two litres")
    assert set(task) == {"id", "title", "description", "created_at"}
    assert task["title"] == "Buy milk"
    assert task["description"] == "Two litres"
    UUID(task["id"])
    assert datetime.fromisoformat(task["created_at"]).utcoffset() == timedelta(0)


def test_create_task_without_description(client):
    assert create(client)["description"] is None


def test_create_trims_title(client):
    assert create(client, "  Buy milk  ")["title"] == "Buy milk"


def test_create_accepts_maximum_lengths(client):
    task = create(client, "a" * 200, description="b" * 2000)
    assert len(task["title"]) == 200
    assert len(task["description"]) == 2000


@pytest.mark.parametrize(
    "body",
    [
        pytest.param({}, id="missing-title"),
        pytest.param({"title": None}, id="null-title"),
        pytest.param({"title": 123}, id="non-string-title"),
        pytest.param({"title": ""}, id="empty-title"),
        pytest.param({"title": "   "}, id="blank-title"),
        pytest.param({"title": "a" * 201}, id="long-title"),
        pytest.param({"title": "ok", "description": "b" * 2001}, id="long-description"),
        pytest.param({"title": "ok", "id": "client-set"}, id="unknown-field"),
    ],
)
def test_create_rejects_invalid_body(client, body):
    assert client.post("/tasks", json=body).status_code == 422
    assert client.get("/tasks").json() == []


@pytest.mark.parametrize(
    ("body", "loc"),
    [
        pytest.param(rb'{"title": "\ud800"}', ["body", "title"], id="lone-surrogate"),
        pytest.param(b'{"title": NaN}', ["body", "title"], id="nan"),
        pytest.param(
            rb'{"title": "ok", "\ud800": 1}', ["body"], id="surrogate-field-name"
        ),
    ],
)
def test_create_rejects_input_that_cannot_be_echoed(client, body, loc):
    """Sent as raw bytes because the client cannot encode these values itself."""
    response = client.post(
        "/tasks", content=body, headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 422
    [error] = response.json()["detail"]
    assert error["loc"] == loc
    assert "input" not in error
    assert client.get("/tasks").json() == []


# List


def test_list_empty(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == []


def test_list_in_creation_order(client):
    tasks = [create(client, title) for title in ("c", "a", "b")]
    assert client.get("/tasks").json() == tasks


@pytest.mark.parametrize(
    ("params", "expected"),
    [
        pytest.param({}, 50, id="default"),
        pytest.param({"limit": 1}, 1, id="minimum"),
        pytest.param({"limit": 100}, 100, id="maximum"),
    ],
)
def test_list_limit(client, params, expected):
    tasks = [create(client, f"Task {i}") for i in range(101)]
    response = client.get("/tasks", params=params)
    assert response.status_code == 200
    assert response.json() == tasks[:expected]


@pytest.mark.parametrize("limit", ["0", "101", "-1", "abc", "1.5", ""])
def test_list_rejects_invalid_limit(client, limit):
    assert client.get(f"/tasks?limit={limit}").status_code == 422


# Get and delete


def test_get_task(client):
    task = create(client)
    response = client.get(f"/tasks/{task['id']}")
    assert response.status_code == 200
    assert response.json() == task


def test_delete_task(client):
    kept = create(client, "keep")
    deleted = create(client, "delete")
    response = client.delete(f"/tasks/{deleted['id']}")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/tasks/{deleted['id']}").status_code == 404
    assert client.get("/tasks").json() == [kept]


@pytest.mark.parametrize("method", ["GET", "DELETE"])
def test_unknown_id_returns_404(client, method):
    response = client.request(method, f"/tasks/{uuid4()}")
    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


@pytest.mark.parametrize("method", ["GET", "DELETE"])
def test_malformed_id_returns_422(client, method):
    assert client.request(method, "/tasks/not-a-uuid").status_code == 422
