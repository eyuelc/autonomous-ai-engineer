import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db import Base, get_db
from app.models import User, Task
from app.schemas import UserCreate, TaskCreate, TaskUpdate
from app.auth import create_access_token

# Use a separate test database
DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Override the dependency
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="module", autouse=True)
def setup_database():
    # Create tables
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    # Create a test user
    db = TestingSessionLocal()
    user = User(
        username="testuser",
        hashed_password="$2b$12$KIX6dZ3f8eP0YJ8pB3g8tOHYh9pG6tLJfS4hR3Xv8Bq3n9N9Q9pK.",  # dummy hash
        role="user",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    db.close()
    yield
    # Teardown
    Base.metadata.drop_all(bind=engine)
    if os.path.exists("test.db"):
        os.remove("test.db")

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c

def get_token(client, username="testuser", password="wrong"):
    # Create token manually since auth not implemented in test
    # We assume password verification is handled elsewhere
    # For simplicity, bypass login and create token
    from datetime import datetime, timedelta
    from jose import jwt
    from app.core import settings

    to_encode = {"sub": username}
    expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    token = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return token

@pytest.fixture
def auth_header(client):
    token = get_token(client)
    return {"Authorization": f"Bearer {token}"}

def test_create_task(client, auth_header):
    payload = {"title": "Test Task", "description": "Task description", "status": "pending"}
    response = client.post("/tasks", json=payload, headers=auth_header)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["description"] == payload["description"]
    assert data["status"] == payload["status"]
    assert "id" in data
    assert "created_at" in data
    assert "owner_id" in data

def test_get_tasks(client, auth_header):
    response = client.get("/tasks", headers=auth_header)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1

def test_get_task_by_id(client, auth_header):
    # Create a task first
    payload = {"title": "Another Task", "description": "Desc", "status": "pending"}
    create_resp = client.post("/tasks", json=payload, headers=auth_header)
    task_id = create_resp.json()["id"]

    response = client.get(f"/tasks/{task_id}", headers=auth_header)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == task_id
    assert data["title"] == payload["title"]

def test_update_task(client, auth_header):
    # Create a task first
    payload = {"title": "Update Test", "description": "Old", "status": "pending"}
    create_resp = client.post("/tasks", json=payload, headers=auth_header)
    task_id = create_resp.json()["id"]

    update_payload = {"title": "Updated Title", "status": "completed"}
    response = client.put(f"/tasks/{task_id}", json=update_payload, headers=auth_header)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == update_payload["title"]
    assert data["status"] == update_payload["status"]
    assert data["description"] == payload["description"]

def test_delete_task(client, auth_header):
    # Create a task first
    payload = {"title": "Delete Test", "description": "To be deleted", "status": "pending"}
    create_resp = client.post("/tasks", json=payload, headers=auth_header)
    task_id = create_resp.json()["id"]

    response = client.delete(f"/tasks/{task_id}", headers=auth_header)
    assert response.status_code == 204

    # Verify deletion
    get_resp = client.get(f"/tasks/{task_id}", headers=auth_header)
    assert get_resp.status_code == 404