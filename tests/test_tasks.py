from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health_endpoint():
    # When we call GET /health
    response = client.get("/health")

    # Then we should get 200 OK and the expected body
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_task_success():
    payload = {
        "title": "Test task from pytest",
        "description": "Check that creation works",
        "status": "todo",
        "due_datetime": "2030-01-01T10:00:00Z",
    }

    response = client.post("/tasks", json=payload)

    assert response.status_code == 201
    data = response.json()

    # Basic checks on the returned data
    assert data["id"] is not None
    assert data["title"] == payload["title"]
    assert data["description"] == payload["description"]
    assert data["status"] == payload["status"]
    assert "created_at" in data


def test_create_task_invalid_title():
    # Title is only spaces -> should fail validation
    payload = {
        "title": "   ",
        "description": "This should fail",
        "status": "todo",
        "due_datetime": "2030-01-01T10:00:00Z",
    }

    response = client.post("/tasks", json=payload)

    # Pydantic / FastAPI sends 422 on validation errors
    assert response.status_code == 422
