from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200


def test_invalid_spark_job():
    response = client.get("/api/spark/jobs/not-a-real-job")
    assert response.status_code == 404


def test_invalid_slow_request():
    response = client.get("/api/slow?seconds=-1")
    assert response.status_code == 400
