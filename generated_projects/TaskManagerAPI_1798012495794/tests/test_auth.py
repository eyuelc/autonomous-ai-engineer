import os
from datetime import datetime, timedelta

import pytest
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.testclient import TestClient
from jose import jwt, JWTError
from passlib.context import CryptContext

# Import the main FastAPI app
from main import app
from db import SessionLocal, Base, engine
from models import User, Task
from auth import get_password_hash, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES, ALGORITHM, JWT_SECRET_KEY

# Create a test database and override dependencies
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = SessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[Depends] = override_get_db

client = TestClient(app)

@pytest.fixture
def create_test_user():
    db = SessionLocal()
    user = User(
        username="testuser",
        hashed_password=get_password_hash("testpass"),
        role="user",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    db.close()
    yield user
    # cleanup
    db = SessionLocal()
    db.delete(user)
    db.commit()
    db.close()

def test_login_success(create_test_user):
    response = client.post(
        "/login",
        data={"username": "testuser", "password": "testpass"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_failure_wrong_password(create_test_user):
    response = client.post(
        "/login",
        data={"username": "testuser", "password": "wrongpass"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Incorrect username or password"

def get_token(create_test_user):
    response = client.post(
        "/login",
        data={"username": "testuser", "password": "testpass"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    return response.json()["access_token"]

def test_create_task_requires_auth(create_test_user):
    payload = {"title": "Test Task", "description": "A task", "status": "pending"}
    response = client.post("/tasks", json=payload)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

def test_create_task_success(create_test_user, get_token):
    payload = {"title": "Test Task", "description": "A task", "status": "pending"}
    token = get_token
    response = client.post(
        "/tasks",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["owner_id"] == create_test_user.id

def test_get_tasks_list(create_test_user, get_token):
    token = get_token
    client.post(
        "/tasks",
        json={"title": "Task 1", "description": "", "status": "pending"},
        headers={"Authorization": f"Bearer {token}"},
    )
    client.post(
        "/tasks",
        json={"title": "Task 2", "description": "", "status": "completed"},
        headers={"Authorization": f"Bearer {token}"},
    )
    response = client.get("/tasks", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 2

def test_token_expiration(create_test_user, monkeypatch):
    # Patch token expiration to 1 second
    monkeypatch.setattr(auth, "ACCESS_TOKEN_EXPIRE_MINUTES", 0.016)
    token = get_token(create_test_user)
    # Wait for token to expire
    import time
    time.sleep(2)
    response = client.get(
        "/tasks",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Token has expired"

def test_invalid_token(create_test_user):
    response = client.get(
        "/tasks",
        headers={"Authorization": "Bearer invalidtoken"},
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Could not validate credentials"