from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint_shape():
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert "status" in response.json()
    assert "ollama" in response.json()


def test_ask_validates_question():
    response = TestClient(app).post("/ask", json={"question": "x"})
    assert response.status_code == 422
