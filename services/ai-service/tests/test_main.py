# client = TestClient(app)


# def test_root_endpoint():
#     response = client.get("/")
#     assert response.status_code == 200
#     assert response.json()['status'] == 'running'
# def test_health_endpoint():
#     response = client.get('/health')
#     assert response.status_code == 200
#     assert response.json()['status'] == 'healthy'
# def test_analyze_endpoint():
#     response = client.post('/analyze',
#                            json={
#                                  "text": "Python is useful for backend development.",
#                                   "max_results": 3,
#                            }
#                            )
#     assert response.status_code == 200
#     data = response.json()
#     assert "character_count" in data
#     assert "word_count" in data
#     assert "sentence_count" in data
#     assert "average_word_length" in data
#     assert "keywords" in data
# def test_analyze_rejects_empty_text():
# def test_analyze_rejects_whitespace():
# def test_analyze_rejects_invalid_max_results():
# def test_analyze_uses_default_max_results():


from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_analyze_endpoint():
    response = client.post(
        "/analyze",
        json={
            "text": "Python is useful for backend development.",
            "max_results": 3,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "character_count" in data
    assert "word_count" in data
    assert "sentence_count" in data
    assert "average_word_length" in data
    assert "keywords" in data


def test_analyze_rejects_empty_text():
    response = client.post(
        "/analyze",
        json={
            "text": "",
            "max_results": 5,
        },
    )

    assert response.status_code == 422


def test_analyze_rejects_whitespace():
    response = client.post(
        "/analyze",
        json={
            "text": "     ",
            "max_results": 5,
        },
    )

    assert response.status_code == 422


def test_analyze_rejects_invalid_max_results():
    response = client.post(
        "/analyze",
        json={
            "text": "Python is useful.",
            "max_results": 25,
        },
    )

    assert response.status_code == 422


def test_analyze_uses_default_max_results():
    response = client.post(
        "/analyze",
        json={
            "text": "Python is useful.",
        },
    )

    assert response.status_code == 200
