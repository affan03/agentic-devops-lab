import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.store import TaskStore, get_store


@pytest.fixture
def client():
    """A test client backed by a fresh, empty task store."""
    store = TaskStore()
    app.dependency_overrides[get_store] = lambda: store
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
