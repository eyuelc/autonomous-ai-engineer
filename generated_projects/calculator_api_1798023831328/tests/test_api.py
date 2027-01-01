import os
from datetime import datetime
from typing import Dict, Any

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app  # Assuming main.py exposes the FastAPI instance


@pytest.fixture(scope="module")
def client() -> TestClient:
    os.environ["API_KEY"] = "test-secret-key"
    # Recreate database for each test run
    from app.persistence import init_db, SessionLocal
    init_db()
    with TestClient(app) as c:
        yield c
    # Clean up database
    import sqlite3
    conn = sqlite3.connect("calculator.db")
    conn.execute("DELETE FROM calculation")
    conn.commit()
    conn.close()


def perform_operation(client: TestClient, path: str, data: Dict[str, Any]) -> Dict[str, Any]:
    response = client.post(
        path,
        json=data,
        headers={"Authorization": f"Bearer {os.environ['API_KEY']}"}
    )
    return response


def test_add_operation(client: TestClient):
    response = perform_operation(client, "/add", {"operand_a": 10, "operand_b": 5})
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["operation"] == "add"
    assert json_data["operand_a"] == 10
    assert json_data["operand_b"] == 5
    assert json_data["result"] == 15


def test_subtract_operation(client: TestClient):
    response = perform_operation(client, "/subtract", {"operand_a": 10, "operand_b": 5})
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["operation"] == "subtract"
    assert json_data["result"] == 5


def test_multiply_operation(client: TestClient):
    response = perform_operation(client, "/multiply", {"operand_a": 10, "operand_b": 5})
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["operation"] == "multiply"
    assert json_data["result"] == 50


def test_divide_operation(client: TestClient):
    response = perform_operation(client, "/divide", {"operand_a": 10, "operand_b": 5})
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["operation"] == "divide"
    assert json_data["result"] == 2


def test_divide_by_zero(client: TestClient):
    response = perform_operation(client, "/divide", {"operand_a": 10, "operand_b": 0})
    assert response.status_code == 400
    assert response.json()["detail"] == "Division by zero is not allowed."


def test_history_endpoint(client: TestClient):
    # Ensure at least one calculation exists
    perform_operation(client, "/add", {"operand_a": 3, "operand_b": 4})
    response = client.get(
        "/history",
        headers={"Authorization": f"Bearer {os.environ['API_KEY']}"}
    )
    assert response.status_code == 200
    history = response.json()
    assert isinstance(history, list)
    assert len(history) >= 1
    # Verify structure of first entry
    entry = history[0]
    required_keys = {"id", "operation", "operand_a", "operand_b", "result", "timestamp"}
    assert required_keys.issubset(entry.keys())
    # Timestamp format check
    try:
        datetime.fromisoformat(entry["timestamp"])
    except ValueError:
        pytest.fail("Timestamp is not ISO format")


def test_unauthorized_access(client: TestClient):
    response = client.get("/history")
    assert response.status_code == 401
    assert response.json()["detail"] == "Unauthorized"


def test_invalid_payload(client: TestClient):
    response = client.post(
        "/add",
        json={"operand_a": "abc", "operand_b": 5},
        headers={"Authorization": f"Bearer {os.environ['API_KEY']}"}
    )
    assert response.status_code == 422
    error_detail = response.json()["detail"]
    assert any(err["loc"][-1] == "operand_a" for err in error_detail)


def test_missing_api_key(client: TestClient):
    response = client.post(
        "/add",
        json={"operand_a": 1, "operand_b": 2}
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Unauthorized"