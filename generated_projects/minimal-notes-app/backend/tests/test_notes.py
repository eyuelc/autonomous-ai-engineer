import os
import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker, scoped_session

# Import the FastAPI app
from backend.main import app
# Import the Note model for direct DB operations
from backend.database.models import Note

# Configure test database
TEST_DATABASE_URL = "sqlite:///./test_notes.db"

@pytest.fixture(scope="session")
def engine():
    # Create a new test database
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    # Drop all tables if they exist
    Base = Note.__table__.metadata
    Base.drop_all(engine)
    # Create all tables
    Base.create_all(engine)
    yield engine
    # Clean up: drop all tables after tests
    Base.drop_all(engine)
    if os.path.exists("./test_notes.db"):
        os.remove("./test_notes.db")

@pytest.fixture(scope="function")
def db_session(engine):
    """Provide a database session for a single test."""
    connection = engine.connect()
    transaction = connection.begin()
    Session = scoped_session(sessionmaker(bind=connection))
    yield Session
    transaction.rollback()
    connection.close()
    Session.remove()

@pytest.fixture(scope="function")
async def client(db_session):
    """Provide an AsyncClient with dependency overrides."""
    def get_override():
        return db_session

    app.dependency_overrides[app.state.get_db] = get_override
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()

@pytest.mark.asyncio
async def test_create_note(client):
    payload = {"title": "Test Note", "content": "This is a test."}
    response = await client.post("/notes", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["content"] == payload["content"]
    assert "id" in data
    assert "created_at" in data

@pytest.mark.asyncio
async def test_get_notes(client, db_session):
    # Prepopulate the database
    note1 = Note(title="Note 1", content="Content 1")
    note2 = Note(title="Note 2", content="Content 2")
    db_session.add_all([note1, note2])
    db_session.commit()

    response = await client.get("/notes")
    assert response.status_code == 200
    notes = response.json()
    assert isinstance(notes, list)
    assert len(notes) == 2
    titles = {n["title"] for n in notes}
    assert titles == {"Note 1", "Note 2"}

@pytest.mark.asyncio
async def test_delete_note(client, db_session):
    # Create a note to delete
    note = Note(title="Delete Me", content="Will be deleted")
    db_session.add(note)
    db_session.commit()
    note_id = note.id

    # Delete the note
    del_response = await client.delete(f"/notes/{note_id}")
    assert del_response.status_code == 204

    # Verify deletion
    get_response = await client.get("/notes")
    notes = get_response.json()
    ids = {n["id"] for n in notes}
    assert note_id not in ids

    # Deleting non-existent note should return 404
    not_found_response = await client.delete(f"/notes/{note_id}")
    assert not_found_response.status_code == 404
    error = not_found_response.json()
    assert error["detail"] == "Note not found"

# End of tests/test_notes.py