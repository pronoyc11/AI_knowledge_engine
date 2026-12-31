
import pytest
from app.main import app
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_root_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_analyze_endpoint(client):
    response = client.post(
        "/analyze",
        json={
            "text": "Python is useful for backend development.",
            "max_results": 3,
        },
    )

    assert response.status_code == 200
    assert response.headers["X-Cache"] in {
        "HIT",
        "MISS",
        "BYPASS",
    }

    data = response.json()

    assert "character_count" in data
    assert "word_count" in data
    assert "sentence_count" in data
    assert "average_word_length" in data
    assert "keywords" in data
