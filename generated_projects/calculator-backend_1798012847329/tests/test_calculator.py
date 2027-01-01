import os
import pytest
from datetime import datetime
from fastapi.testclient import TestClient

# Import the FastAPI application instance
from app.main import app

# Create a TestClient for the FastAPI app
client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_history():
    """
    Clear the calculation history before each test to ensure isolation.
    """
    # Delete all records from the Calculation table
    # Assuming the app exposes an internal function for database cleanup or we can use SQLAlchemy directly
    from app.database import SessionLocal, Base, engine
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

def test_calculate_valid_expression():
    """
    Test that a valid expression returns the correct result and is stored in history.
    """
    payload = {"expression": "2 + 3 * 4"}
    response = client.post("/calculate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "result" in data
    assert data["result"] == 14.0  # 2 + (3*4) = 14
    assert "timestamp" in data
    assert "expression" in data
    assert data["expression"] == payload["expression"]

def test_calculate_invalid_expression():
    """
    Test that an invalid expression returns a 400 error with a meaningful message.
    """
    payload = {"expression": "2 + * 3"}
    response = client.post("/calculate", json=payload)
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "Invalid expression" in data["detail"]

def test_history_endpoint():
    """
    Test that the history endpoint returns all calculations performed in the current session.
    """
    # Perform two calculations
    client.post("/calculate", json={"expression": "1 + 1"})
    client.post("/calculate", json={"expression": "2 * 3"})
    # Retrieve history
    response = client.get("/history")
    assert response.status_code == 200
    history = response.json()
    assert isinstance(history, list)
    assert len(history) == 2
    # Verify that the entries are correct
    expressions = [entry["expression"] for entry in history]
    results = [entry["result"] for entry in history]
    assert expressions == ["1 + 1", "2 * 3"]
    assert results == [2.0, 6.0]

def test_history_order():
    """
    Ensure that the history entries are returned in chronological order.
    """
    # Perform calculations with a slight delay to differentiate timestamps
    import time
    client.post("/calculate", json={"expression": "5"})
    time.sleep(0.01)
    client.post("/calculate", json={"expression": "10"})
    response = client.get("/history")
    assert response.status_code == 200
    history = response.json()
    timestamps = [datetime.fromisoformat(entry["timestamp"]) for entry in history]
    assert timestamps == sorted(timestamps)

def test_calculate_missing_expression():
    """
    Test that missing expression field returns 422 Unprocessable Entity.
    """
    response = client.post("/calculate", json={})
    assert response.status_code == 422
    data = response.json()
    assert "detail" in data

def test_calculate_non_numeric_result():
    """
    Test that expressions resulting in non-numeric types are handled gracefully.
    """
    payload = {"expression": "\"hello\" + \" world\""}
    response = client.post("/calculate", json=payload)
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "Unsupported operation" in data["detail"]