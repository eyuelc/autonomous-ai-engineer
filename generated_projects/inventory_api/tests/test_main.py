import pytest
from fastapi.testclient import TestClient
from app.main import app, SessionLocal, Base, engine, Category

# Use a fresh database for each test
@pytest.fixture(autouse=True)
def prepare_db():
    # Recreate all tables
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c

# Helper to create a category via API

def create_category(client, name, description=None):
    payload = {"name": name}
    if description:
        payload["description"] = description
    response = client.post("/api/categories", json=payload)
    return response

def test_create_category_success(client):
    resp = create_category(client, "Electronics", "Devices")
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "Electronics"
    assert data["description"] == "Devices"
    assert "id" in data

def test_create_category_duplicate(client):
    create_category(client, "Books")
    resp = create_category(client, "Books")
    assert resp.status_code == 400
    assert "unique" in resp.json()["detail"].lower()

def test_list_categories(client):
    create_category(client, "Clothing")
    create_category(client, "Toys")
    resp = client.get("/api/categories")
    assert resp.status_code == 200
    data = resp.json()
    names = {cat["name"] for cat in data}
    assert names == {"Clothing", "Toys"}
