import pytest
from fastapi.testclient import TestClient
from datetime import datetime

from main import app
from db.database import SessionLocal, engine
from db.models import Base, Note


@pytest.fixture(scope="session")
def test_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(test_db):
    client = TestClient(app)
    yield client
    # teardown handled by session fixture


def test_create_note(client):
    payload = {
        "title": "Test Note",
        "content": "This is a test note."
    }
    response = client.post("/notes", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["content"] == payload["content"]
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


def test_get_note_by_id(client):
    # Create a note first
    payload = {"title": "Get Note", "content": "Content for get."}
    create_resp = client.post("/notes", json=payload)
    note_id = create_resp.json()["id"]

    # Retrieve the note
    get_resp = client.get(f"/notes/{note_id}")
    assert get_resp.status_code == 200
    data = get_resp.json()
    assert data["id"] == note_id
    assert data["title"] == payload["title"]
    assert data["content"] == payload["content"]


def test_update_note(client):
    payload = {"title": "Old Title", "content": "Old content"}
    create_resp = client.post("/notes", json=payload)
    note_id = create_resp.json()["id"]

    update_payload = {"title": "New Title", "content": "New content"}
    update_resp = client.put(f"/notes/{note_id}", json=update_payload)
    assert update_resp.status_code == 200
    updated = update_resp.json()
    assert updated["title"] == update_payload["title"]
    assert updated["content"] == update_payload["content"]


def test_delete_note(client):
    payload = {"title": "To be deleted", "content": "Will be removed"}
    create_resp = client.post("/notes", json=payload)
    note_id = create_resp.json()["id"]

    delete_resp = client.delete(f"/notes/{note_id}")
    assert delete_resp.status_code == 204

    # Verify deletion
    get_resp = client.get(f"/notes/{note_id}")
    assert get_resp.status_code == 404


def test_list_notes(client):
    # Ensure at least one note exists
    client.post("/notes", json={"title": "List 1", "content": "Content 1"})
    client.post("/notes", json={"title": "List 2", "content": "Content 2"})

    list_resp = client.get("/notes")
    assert list_resp.status_code == 200
    notes = list_resp.json()
    assert isinstance(notes, list)
    assert len(notes) >= 2
    titles = {note["title"] for note in notes}
    assert "List 1" in titles and "List 2" in titles